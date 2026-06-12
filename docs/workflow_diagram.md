# LMS Automation Workflow Diagram

This document contains a Mermaid flowchart illustrating the step-by-step automation logic for the Track-Based LMS Engine.

```mermaid
graph TD
    Start([Student Visits LMS]) --> SelectTrack[Step 1: Student selects a track]
    SelectTrack --> SaveTrack[(Store selected track in DB)]
    SaveTrack --> GenPath[Step 2: Generate learning path & personalized roadmap]
    GenPath --> InitModule[Unlock Module 1, Lock others]
    InitModule --> InitLesson[Unlock Lesson 1, Lock Lessons 2-5]
    
    InitLesson --> ViewLesson{Student interacts with current lesson}
    ViewLesson -->|Incomplete| ViewLesson
    ViewLesson -->|Click Complete| CompleteLesson[Update Progress: Mark Lesson completed]
    
    CompleteLesson --> CheckAllLessons{Are all 5 lessons completed?}
    
    CheckAllLessons -->|No| UnlockNextLesson[Unlock Next Lesson in sequence]
    UnlockNextLesson --> ViewLesson
    
    CheckAllLessons -->|Yes| QuizRedirect[Step 5: Redirect to Module Quiz automatically]
    
    QuizRedirect --> TakeQuiz{Student takes & passes quiz}
    TakeQuiz -->|Fail| TakeQuiz
    TakeQuiz -->|Pass| CompleteModule[Mark Module Completed]
    
    CompleteModule --> CheckNextModule{Is there a next module?}
    CheckNextModule -->|Yes| UnlockNextModule[Unlock Next Module in sequence]
    UnlockNextModule --> UnlockFirstLessonOfNewModule[Unlock Lesson 1 of next module]
    UnlockFirstLessonOfNewModule --> ViewLesson
    
    CheckNextModule -->|No| TrackCompleted[Track Completed!]
    
    %% Real-time Dashboard Updates
    CompleteLesson -.-> UpdateDash[Step 6: Update progress dashboard in real-time]
    CompleteModule -.-> UpdateDash
    UpdateDash -.-> DashDetails[Calculate: Completion %, Current Streak, Next Lesson, Unlocked Modules]
```

## Description of States and Triggers

1. **Track Selection**: Triggered when a new user selects one of the four main tracks (Software Development, AI Automation, AI Foundations, AI Content Creation). This initializes their learning path.
2. **Learning Path Generation**: Sets up the user's progress records. By default, Module 1 and Lesson 1 are unlocked, while all subsequent lessons and modules remain locked.
3. **Sequential Unlocking**: Unlocks Lesson `N+1` only after Lesson `N` is marked as complete.
4. **Quiz Redirection**: Triggered automatically when Lesson 5 of the current module is completed. The user cannot access lessons in the next module until they complete and submit the quiz for the current module.
5. **Module Completion & Transition**: Submitting the quiz completes the module and unlocks the first lesson of the next module.
6. **Real-time Dashboard**: All progress metrics (Completion %, Streak, Next Lesson) recalculate instantly upon any completion.
