import json
import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
from . import models, schemas

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(username=user.username)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_tracks(db: Session):
    return db.query(models.Track).all()

def get_track(db: Session, track_id: int):
    return db.query(models.Track).filter(models.Track.id == track_id).first()

def get_user_active_track(db: Session, user_id: int):
    # Returns the UserTrack association for the user
    return db.query(models.UserTrack).filter(models.UserTrack.user_id == user_id).first()

def enroll_in_track(db: Session, user_id: int, track_id: int):
    # 1. Clean up any previous track enrollment & progress (to allow re-selecting or clean restarts)
    db.query(models.UserTrack).filter(models.UserTrack.user_id == user_id).delete()
    db.query(models.UserLessonProgress).filter(models.UserLessonProgress.user_id == user_id).delete()
    db.query(models.UserModuleProgress).filter(models.UserModuleProgress.user_id == user_id).delete()
    db.commit()

    # 2. Create UserTrack
    user_track = models.UserTrack(
        user_id=user_id,
        track_id=track_id,
        enrolled_at=datetime.datetime.utcnow(),
        streak=0,
        last_active_date=None
    )
    db.add(user_track)
    db.commit()
    db.refresh(user_track)

    # 3. Initialize Learning Path (Step 2 & 3)
    track_modules = db.query(models.Module).filter(models.Module.track_id == track_id).order_by(models.Module.order_index).all()
    
    for idx_mod, module in enumerate(track_modules):
        # Only Module 1 is unlocked initially
        mod_unlocked = (idx_mod == 0)
        module_progress = models.UserModuleProgress(
            user_id=user_id,
            module_id=module.id,
            is_unlocked=mod_unlocked,
            is_completed=False,
            quiz_score=None
        )
        db.add(module_progress)
        
        # Initialize lessons
        lessons = db.query(models.Lesson).filter(models.Lesson.module_id == module.id).order_by(models.Lesson.order_index).all()
        for idx_les, lesson in enumerate(lessons):
            # Only Lesson 1 of Module 1 is unlocked initially
            les_unlocked = (idx_mod == 0 and idx_les == 0)
            lesson_progress = models.UserLessonProgress(
                user_id=user_id,
                lesson_id=lesson.id,
                is_unlocked=les_unlocked,
                is_completed=False
            )
            db.add(lesson_progress)
            
    db.commit()
    return user_track

def get_modules_with_progress(db: Session, user_id: int, track_id: int):
    # Fetch all modules for this track
    modules = db.query(models.Module).filter(models.Module.track_id == track_id).order_by(models.Module.order_index).all()
    
    result = []
    for mod in modules:
        mod_prog = db.query(models.UserModuleProgress).filter(
            and_(models.UserModuleProgress.user_id == user_id, models.UserModuleProgress.module_id == mod.id)
        ).first()
        
        is_completed = mod_prog.is_completed if mod_prog else False
        is_unlocked = mod_prog.is_unlocked if mod_prog else False
        
        # Get lessons with progress
        lessons = db.query(models.Lesson).filter(models.Lesson.module_id == mod.id).order_by(models.Lesson.order_index).all()
        lessons_data = []
        for les in lessons:
            les_prog = db.query(models.UserLessonProgress).filter(
                and_(models.UserLessonProgress.user_id == user_id, models.UserLessonProgress.lesson_id == les.id)
            ).first()
            
            lessons_data.append(schemas.LessonResponse(
                id=les.id,
                module_id=les.module_id,
                name=les.name,
                content=les.content,
                order_index=les.order_index,
                is_completed=les_prog.is_completed if les_prog else False,
                is_unlocked=les_prog.is_unlocked if les_prog else False
            ))
            
        result.append(schemas.ModuleResponse(
            id=mod.id,
            track_id=mod.track_id,
            name=mod.name,
            order_index=mod.order_index,
            is_completed=is_completed,
            is_unlocked=is_unlocked,
            lessons=lessons_data,
            has_quiz=True if mod.quiz else False
        ))
    return result

def update_user_streak(db: Session, user_track: models.UserTrack):
    today = datetime.date.today()
    if user_track.last_active_date is None:
        user_track.streak = 1
    else:
        delta = today - user_track.last_active_date
        if delta.days == 1:
            # Active yesterday, increment streak
            user_track.streak += 1
        elif delta.days > 1:
            # Reset streak to 1
            user_track.streak = 1
        # If delta.days == 0 (already active today), streak stays the same

    user_track.last_active_date = today
    db.commit()

def complete_lesson(db: Session, user_id: int, lesson_id: int):
    # 1. Fetch lesson
    lesson = db.query(models.Lesson).filter(models.Lesson.id == lesson_id).first()
    if not lesson:
        return None
        
    # 2. Get lesson progress
    les_prog = db.query(models.UserLessonProgress).filter(
        and_(models.UserLessonProgress.user_id == user_id, models.UserLessonProgress.lesson_id == lesson_id)
    ).first()
    
    if not les_prog or not les_prog.is_unlocked:
        raise ValueError("Lesson is locked or not initialized for this user")
        
    if les_prog.is_completed:
        # Already completed, just return current status
        return les_prog

    # 3. Complete current lesson
    les_prog.is_completed = True
    les_prog.completed_at = datetime.datetime.utcnow()
    
    # 4. Update user streak
    user_track = get_user_active_track(db, user_id)
    if user_track:
        update_user_streak(db, user_track)
        
    # 5. Sequential Unlock: find the next lesson in the current module (e.g. order_index + 1)
    next_lesson = db.query(models.Lesson).filter(
        and_(models.Lesson.module_id == lesson.module_id, models.Lesson.order_index == lesson.order_index + 1)
    ).first()
    
    if next_lesson:
        next_les_prog = db.query(models.UserLessonProgress).filter(
            and_(models.UserLessonProgress.user_id == user_id, models.UserLessonProgress.lesson_id == next_lesson.id)
        ).first()
        if next_les_prog:
            next_les_prog.is_unlocked = True
            
    db.commit()
    db.refresh(les_prog)
    return les_prog

def get_dashboard_progress(db: Session, user_id: int):
    user_track = get_user_active_track(db, user_id)
    if not user_track:
        return None
        
    track_id = user_track.track_id
    track = get_track(db, track_id)
    
    # Calculate Completion %
    # Total lessons in track
    all_lessons = db.query(models.Lesson).join(models.Module).filter(models.Module.track_id == track_id).all()
    total_lessons = len(all_lessons)
    
    if total_lessons == 0:
        pct = 0.0
    else:
        # Total completed lessons
        completed_lessons = db.query(models.UserLessonProgress).join(models.Lesson).join(models.Module).filter(
            and_(
                models.UserLessonProgress.user_id == user_id,
                models.Module.track_id == track_id,
                models.UserLessonProgress.is_completed == True
            )
        ).count()
        pct = round((completed_lessons / total_lessons) * 100, 1)
        
    # Find next lesson: unlocked but not completed, sorted by module order and lesson order
    next_les = db.query(models.Lesson).join(models.UserLessonProgress).join(models.Module).filter(
        and_(
            models.UserLessonProgress.user_id == user_id,
            models.Module.track_id == track_id,
            models.UserLessonProgress.is_unlocked == True,
            models.UserLessonProgress.is_completed == False
        )
    ).order_by(models.Module.order_index, models.Lesson.order_index).first()
    
    next_lesson_resp = None
    if next_les:
        # Also need completion/unlocked details for response
        les_prog = db.query(models.UserLessonProgress).filter(
            and_(models.UserLessonProgress.user_id == user_id, models.UserLessonProgress.lesson_id == next_les.id)
        ).first()
        next_lesson_resp = schemas.LessonResponse(
            id=next_les.id,
            module_id=next_les.module_id,
            name=next_les.name,
            content=next_les.content,
            order_index=next_les.order_index,
            is_completed=les_prog.is_completed if les_prog else False,
            is_unlocked=les_prog.is_unlocked if les_prog else False
        )
        
    # Unlocked modules count
    unlocked_mod_count = db.query(models.UserModuleProgress).join(models.Module).filter(
        and_(
            models.UserModuleProgress.user_id == user_id,
            models.Module.track_id == track_id,
            models.UserModuleProgress.is_unlocked == True
        )
    ).count()
    
    total_mod_count = db.query(models.Module).filter(models.Module.track_id == track_id).count()
    
    track_resp = schemas.TrackResponse(
        id=track.id,
        name=track.name,
        description=track.description
    )
    
    return schemas.DashboardProgressResponse(
        completion_percentage=pct,
        streak=user_track.streak,
        next_lesson=next_lesson_resp,
        unlocked_modules_count=unlocked_mod_count,
        total_modules_count=total_mod_count,
        active_track=track_resp
    )

def get_module_quiz(db: Session, module_id: int):
    return db.query(models.Quiz).filter(models.Quiz.module_id == module_id).first()

def submit_quiz(db: Session, user_id: int, module_id: int, answers: list[schemas.QuizAnswerSubmission]):
    # 1. Fetch quiz
    quiz = get_module_quiz(db, module_id)
    if not quiz:
        raise ValueError("Quiz not found for this module")
        
    # 2. Parse questions
    questions = json.loads(quiz.question_json)
    correct_count = 0
    total_questions = len(questions)
    
    # Create answer mapping for quick grading
    answers_map = {ans.question_id: ans.selected_option_index for ans in answers}
    
    for q in questions:
        q_id = q["id"]
        correct_idx = q["correct_option_index"]
        if q_id in answers_map and answers_map[q_id] == correct_idx:
            correct_count += 1
            
    # Calculate score percentage
    score_pct = int((correct_count / total_questions) * 100)
    passed = score_pct >= 60  # 60% passing score
    
    next_lesson_id = None
    next_module_id = None
    
    # Fetch module progress
    mod_prog = db.query(models.UserModuleProgress).filter(
        and_(models.UserModuleProgress.user_id == user_id, models.UserModuleProgress.module_id == module_id)
    ).first()
    
    if not mod_prog:
        raise ValueError("Module progress not initialized for user")
        
    if passed:
        # Save score and completion
        mod_prog.is_completed = True
        mod_prog.quiz_score = score_pct
        mod_prog.completed_at = datetime.datetime.utcnow()
        
        # Unlock next module and its first lesson
        current_module = db.query(models.Module).filter(models.Module.id == module_id).first()
        track_id = current_module.track_id
        
        next_module = db.query(models.Module).filter(
            and_(models.Module.track_id == track_id, models.Module.order_index == current_module.order_index + 1)
        ).first()
        
        if next_module:
            next_module_id = next_module.id
            next_mod_prog = db.query(models.UserModuleProgress).filter(
                and_(models.UserModuleProgress.user_id == user_id, models.UserModuleProgress.module_id == next_module.id)
            ).first()
            if next_mod_prog:
                next_mod_prog.is_unlocked = True
                
            # Unlock the first lesson of the next module
            first_lesson_next = db.query(models.Lesson).filter(
                and_(models.Lesson.module_id == next_module.id, models.Lesson.order_index == 1)
            ).first()
            
            if first_lesson_next:
                next_lesson_id = first_lesson_next.id
                next_les_prog = db.query(models.UserLessonProgress).filter(
                    and_(models.UserLessonProgress.user_id == user_id, models.UserLessonProgress.lesson_id == first_lesson_next.id)
                ).first()
                if next_les_prog:
                    next_les_prog.is_unlocked = True
                    
        message = f"Congratulations! You passed the quiz with a score of {score_pct}%. The next module is now unlocked."
    else:
        message = f"You scored {score_pct}% ({correct_count}/{total_questions}). The passing grade is 60%. Please review the lessons and try again!"
        
    db.commit()
    
    return schemas.QuizSubmitResponse(
        passed=passed,
        score=score_pct,
        total_questions=total_questions,
        next_lesson_id=next_lesson_id,
        next_module_id=next_module_id,
        message=message
    )
