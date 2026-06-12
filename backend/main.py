from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import json
from typing import List

from .database import engine, get_db, Base
from . import models, schemas, crud, seed

# Initialize Database tables if not already created
Base.metadata.create_all(bind=engine)

app = FastAPI(title="LMS Track-Based Automation Engine API")

@app.on_event("startup")
def startup_seed_database():
    seed.seed_db()

# Configure CORS so the frontend client can connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/users/login", response_model=schemas.UserResponse)
def login_or_register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user_in.username)
    if not db_user:
        db_user = crud.create_user(db, user_in)
    return db_user

@app.get("/api/tracks", response_model=List[schemas.TrackResponse])
def get_tracks(db: Session = Depends(get_db)):
    return crud.get_tracks(db)

@app.post("/api/tracks/select")
def select_track(req: schemas.UserTrackSelect, db: Session = Depends(get_db)):
    # Verify track exists
    track = crud.get_track(db, req.track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    # Initialize track enrollment & roadmap progress
    crud.enroll_in_track(db, req.user_id, req.track_id)
    return {"message": f"Successfully enrolled in track '{track.name}'"}

@app.get("/api/progress/{user_id}", response_model=schemas.DashboardProgressResponse)
def get_user_progress(user_id: int, db: Session = Depends(get_db)):
    prog = crud.get_dashboard_progress(db, user_id)
    if not prog:
        raise HTTPException(status_code=400, detail="User is not currently enrolled in any track")
    return prog

@app.get("/api/roadmap/{user_id}", response_model=List[schemas.ModuleResponse])
def get_user_roadmap(user_id: int, db: Session = Depends(get_db)):
    user_track = crud.get_user_active_track(db, user_id)
    if not user_track:
        raise HTTPException(status_code=400, detail="User is not enrolled in any track")
    
    return crud.get_modules_with_progress(db, user_id, user_track.track_id)

@app.post("/api/lessons/complete")
def complete_lesson(req: schemas.LessonCompleteRequest, db: Session = Depends(get_db)):
    try:
        les_prog = crud.complete_lesson(db, req.user_id, req.lesson_id)
        if not les_prog:
            raise HTTPException(status_code=404, detail="Lesson progress not found")
        return {"message": "Lesson completed successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/quizzes/{module_id}", response_model=schemas.QuizResponse)
def get_quiz(module_id: int, db: Session = Depends(get_db)):
    quiz = crud.get_module_quiz(db, module_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found for this module")
    
    # Parse questions from JSON and return them without the correct answer indices
    questions_list = json.loads(quiz.question_json)
    client_questions = []
    for q in questions_list:
        client_questions.append(
            schemas.QuizQuestion(
                id=q["id"],
                question=q["question"],
                options=q["options"]
            )
        )
        
    return schemas.QuizResponse(
        id=quiz.id,
        module_id=quiz.module_id,
        questions=client_questions
    )

@app.post("/api/quizzes/submit", response_model=schemas.QuizSubmitResponse)
def submit_quiz(req: schemas.QuizSubmitRequest, db: Session = Depends(get_db)):
    try:
        res = crud.submit_quiz(db, req.user_id, req.module_id, req.answers)
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# Mount static files at root
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

