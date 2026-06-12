# Database Schema and ERD

This document outlines the database design for the Track-Based LMS Automation Engine. The database is implemented using SQLAlchemy with SQLite3.

## Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS {
        int id PK
        string username
        datetime created_at
    }

    TRACKS {
        int id PK
        string name
        string description
    }

    MODULES {
        int id PK
        int track_id FK
        string name
        int order_index
    }

    LESSONS {
        int id PK
        int module_id FK
        string name
        string content
        int order_index
    }

    QUIZZES {
        int id PK
        int module_id FK
        string question_json
    }

    USER_TRACKS {
        int id PK
        int user_id FK
        int track_id FK
        datetime enrolled_at
        int streak
        date last_active_date
    }

    USER_LESSON_PROGRESS {
        int id PK
        int user_id FK
        int lesson_id FK
        boolean is_completed
        boolean is_unlocked
        datetime completed_at
    }

    USER_MODULE_PROGRESS {
        int id PK
        int user_id FK
        int module_id FK
        boolean is_completed
        boolean is_unlocked
        int quiz_score
        datetime completed_at
    }

    USERS ||--o{ USER_TRACKS : enlists
    USERS ||--o{ USER_LESSON_PROGRESS : completes
    USERS ||--o{ USER_MODULE_PROGRESS : unlocks
    TRACKS ||--o{ MODULES : contains
    TRACKS ||--o{ USER_TRACKS : used_by
    MODULES ||--o{ LESSONS : contains
    MODULES ||--o{ QUIZZES : contains
    MODULES ||--o{ USER_MODULE_PROGRESS : tracks
    LESSONS ||--o{ USER_LESSON_PROGRESS : tracks
```

## Table Specifications

### 1. `users`
Represents the students enrolled in the system.
- `id` (Integer, Primary Key): Unique identifier.
- `username` (String): Unique username.
- `created_at` (DateTime): Timestamp of user creation.

### 2. `tracks`
The general subjects a student can select.
- `id` (Integer, Primary Key).
- `name` (String): Track name (e.g. `Software Development`, `AI Automation`).
- `description` (String): Detailed text about the track.

### 3. `modules`
Subdivisions of tracks. Each track contains multiple modules.
- `id` (Integer, Primary Key).
- `track_id` (Integer, Foreign Key -> `tracks.id`).
- `name` (String): Name of the module (e.g. `Introduction to Python`).
- `order_index` (Integer): The sequential order of this module within the track.

### 4. `lessons`
Micro-lessons within modules. Exactly 5 lessons per module.
- `id` (Integer, Primary Key).
- `module_id` (Integer, Foreign Key -> `modules.id`).
- `name` (String): Name of the micro-lesson.
- `content` (String): Markdown/HTML content of the lesson.
- `order_index` (Integer): Order of the lesson within the module (1 to 5).

### 5. `quizzes`
A quiz that tests the student's knowledge after completing all 5 lessons of a module.
- `id` (Integer, Primary Key).
- `module_id` (Integer, Foreign Key -> `modules.id`).
- `question_json` (String): JSON-formatted string storing the list of questions, options, and correct answers.

### 6. `user_tracks`
Tracks user selection and metrics for a specific track.
- `id` (Integer, Primary Key).
- `user_id` (Integer, Foreign Key -> `users.id`).
- `track_id` (Integer, Foreign Key -> `tracks.id`).
- `enrolled_at` (DateTime): Timestamp when user enrolled in this track.
- `streak` (Integer): Day streak of consecutive active days.
- `last_active_date` (Date): The last calendar date the user completed a lesson.

### 7. `user_lesson_progress`
Logs progress details for lessons.
- `id` (Integer, Primary Key).
- `user_id` (Integer, Foreign Key -> `users.id`).
- `lesson_id` (Integer, Foreign Key -> `lessons.id`).
- `is_completed` (Boolean): True if completed.
- `is_unlocked` (Boolean): True if the student is currently allowed to access this lesson.
- `completed_at` (DateTime): Timestamp when completed.

### 8. `user_module_progress`
Logs progress details for modules.
- `id` (Integer, Primary Key).
- `user_id` (Integer, Foreign Key -> `users.id`).
- `module_id` (Integer, Foreign Key -> `modules.id`).
- `is_completed` (Boolean): True if the module quiz is passed and module completed.
- `is_unlocked` (Boolean): True if the module is unlocked.
- `quiz_score` (Integer): Score achieved on the module quiz.
- `completed_at` (DateTime): Timestamp when module completed.
