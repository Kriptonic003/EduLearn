# LMS Automation Logic Specification

This document details the automation rules and computations that drive the LMS Track-Based Engine.

---

## 1. Track Selection & Learning Path Generation

### Trigger
* A POST request is made to `/api/tracks/select` with `user_id` and `track_id`.

### Automation Action
1. Verify if the selected track exists.
2. Store the selection in the `user_tracks` table.
3. Fetch all modules and lessons belonging to this track, ordered by `module.order_index` and `lesson.order_index`.
4. Initialize user progress records in `user_module_progress` and `user_lesson_progress`:
   - **First Module & First Lesson**:
     - Create a record in `user_module_progress` for the first module with `is_unlocked = True`, `is_completed = False`.
     - Create a record in `user_lesson_progress` for the first lesson (Module 1, Lesson 1) with `is_unlocked = True`, `is_completed = False`.
   - **Remaining Modules & Lessons**:
     - Create progress records with both `is_unlocked = False` and `is_completed = False`.

---

## 2. Sequential Micro-Lesson Unlocking

### Trigger
* A POST request to `/api/lessons/complete` with `user_id` and `lesson_id`.

### Automation Action
1. Mark the current lesson `L` as completed (`is_completed = True`, `completed_at = DateTime.now()`).
2. Identify the next lesson `L_next` in the sequence:
   - Within the same module: Lesson `N+1` (where `N` is current lesson's `order_index`).
   - If `L` is Lesson 5 (final lesson in module), do not unlock another lesson. Instead, set the state to **Quiz Pending**.
3. If `L_next` is found in the same module:
   - Set `L_next.is_unlocked = True`.
4. Recalculate streak and dashboard statistics.

---

## 3. Quiz Redirection

### Trigger
* Completion of Lesson 5 of the current active module.

### Automation Action
1. When Lesson 5 is marked completed, the system detects that all 5 lessons of Module `M` are complete.
2. The user dashboard state for the module transitions to `Quiz Ready`.
3. The frontend interface intercepts the next action and automatically renders the Quiz UI for the module, preventing access to any further lessons.
4. The backend rejects attempts to mark any other lessons complete until the quiz is completed.

---

## 4. Module Unlocking & Quiz Submission

### Trigger
* A POST request to `/api/quizzes/submit` with `user_id`, `module_id`, and `answers`.

### Automation Action
1. Grade the submission against correct answers in `quizzes.question_json`.
2. If the user passes (e.g., score >= 60% or 3 out of 5 correct):
   - Mark Module `M` as completed in `user_module_progress` (`is_completed = True`, `completed_at = DateTime.now()`).
   - Identify the next module `M_next` (with `order_index = M.order_index + 1`).
   - If `M_next` exists:
     - Mark `M_next` as unlocked (`is_unlocked = True`).
     - Unlock the first lesson (Lesson 1) of `M_next` (`is_unlocked = True`).
   - Return status `passed = True`.
3. If the user fails:
   - Return status `passed = False` with details, allowing them to retry the quiz.

---

## 5. Progress Dashboard Statistics Calculation

### Metrics Updated in Real Time
1. **Completion Percentage**:
   $$\text{Completion \%} = \left( \frac{\text{Total Completed Lessons in Track}}{\text{Total Lessons in Track}} \right) \times 100$$
   *(Note: Since each module has 5 lessons, a track with $M$ modules has $5M$ lessons. Quizzes are separate hurdles for unlocking the next module, but completion % is tied directly to completed lessons, or we can include quizzes in progress calculation if preferred. Here, we calculate completion based on completed lessons).*

2. **Current Streak**:
   - Updates when a student completes a lesson.
   - If the difference between `today` and `last_active_date` is:
     - **Exactly 0 days** (already active today) or **1 day** (active yesterday):
       - If 1 day: increment `streak` by 1. Update `last_active_date = today`.
       - If 0 days: keep `streak` unchanged.
     - **Greater than 1 day**:
       - Reset `streak` to 1. Update `last_active_date = today`.
   - If the user had no previous activity: set `streak` to 1, `last_active_date = today`.

3. **Next Lesson**:
   - The lowest-ordered lesson where `is_unlocked = True` and `is_completed = False`.

4. **Unlocked Modules**:
   - Count of modules where `user_module_progress.is_unlocked = True`.
