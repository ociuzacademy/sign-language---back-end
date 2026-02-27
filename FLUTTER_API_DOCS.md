# 💎 Sign Academy: Backend API Specification (FOR FLUTTER)

This document details the REST endpoints implemented for the Sign Academy Flutter app.

**Base URL:** `http://<your-server-ip>:8000/api/`

---

## 1. 🔐 Identity & Access
### **POST /auth/register**
- **Payload:** `{ "name": "John", "email": "john@example.com", "password": "secure123", "phone": "1234567890" }`
- **Returns:** `{ "token": "...", "userID": 1 }`

### **POST /auth/login**
- **Payload:** `{ "email": "john@example.com", "password": "secure123" }`
- **Returns:** `{ "token": "...", "userProfile": { "id": 1, "name": "John", ... } }`

### **GET /auth/validate-token**
- **Returns:** `200 OK`

---

## 2. 📚 Learning Architecture
### **GET /categories**
- **Returns:** `[ { "id": 1, "title": "Alphabets", "icon_url": "...", "progress_percentage": 45, "is_locked": false } ]`

### **GET /categories/{id}/lessons**
- **Returns:** `[ { "id": 1, "lesson_title": "Letter A", "type": "video", "status": "completed" } ]`

### **GET /lessons/{id}**
- **Returns:** `{ "id": 1, "title": "Letter A", "theory": "...", "video_url": "...", "practice_tips": "..." }`

---

## 3. 🎯 Quizzes & Mastery (Joy Moments)

### **GET /quizzes/**
- **Description:** Retrieve a list of all global quizzes available.
- **Returns:** `[ { "id": 1, "title": "Advanced Alphabet Quiz", "description": "...", "question_count": 10, "created_at": "..." } ]`

### **GET /quizzes/{id}/**
- **Description:** Get all questions for a specific quiz.
- **Returns:** `{ "quiz_title": "...", "description": "...", "questions": [ { "id": 1, "text": "...", "options": [...] } ] }`

### **POST /quizzes/{id}/submit/**
- **Description:** Submit user's answers to a specific global quiz and compute their score.
- **Payload:** `{ "user_id": 1, "answers": [ { "question_id": 1, "selected_option": 2 } ] }`
- **Returns:** `{ "status": "success", "score": 8, "total_questions": 10, "percentage": 80.0, "message": "Quiz passed. You scored 8 out of 10." }`

### **GET /quizzes/attempts/{user_id}/**
- **Description:** Get a history of all quizzes taken by a specific user.
- **Returns:** `[ { "id": 1, "quiz_title": "...", "score": 8, "total_questions": 10, "completed_at": "..." } ]`

### **GET /levels/{levelId}/questions**
- **Returns:** 5 random questions for the level.
- **Includes:** `id, video_url, text, options[], correct_id`.

### **POST /levels/{levelId}/submit**
- **Payload:** `{ "user_id": 1, "score": 80, "time_taken": 45, "answers": [...] }`
- **Returns (Joy JSON):** `{ "xp_gained": 160, "gems_earned": 8, "pass_status": true, "streak_bonus": 5, "rank_change": "+2" }`

### **POST /modules/{id}/complete**
- **Purpose:** Triggers "Section Cleared" celebration.
- **Returns:** `{ "badge_earned_id": 1, "unlock_next_module_id": 2 }`

---

## 4. ⚡ User Vitality & Streaks
### **GET /user/vitals?user_id=1**
- **Returns:** `{ "current_streak": 5, "total_xp": 1200, "gem_count": 50, "lives_remaining": 5 }`

### **POST /user/daily-checkin**
- **Payload:** `{ "user_id": 1 }`
- **Returns:** `{ "streak_extended": true, "current_streak": 6 }`

### **GET /user/milestones?user_id=1**
- **Returns:** `{ "progress": "12/50 XP today" }`

---

## 5. 🏆 Social & Competition
### **GET /leaderboard**
- **Returns:** Top 10 users ranked by XP.

### **GET /user/achievements?user_id=1**
- **Returns:** List of badges with `is_unlocked` status.

---

## 6. 👁️ AI Vision Engine
### **POST /ai/verify-gesture**
- **Payload:** `{ "expected_sign_id": 5, "landmarks": [...] }` (Send MediaPipe landmarks for best performance)
- **Returns**: `{ "is_correct": true, "accuracy_score": 0.92, "feedback_message": "Perfect form!" }`

### **POST /userapp/detect-sign/**
- **Purpose**: Recognize a sign from a camera snapshot or a short video.
- **Payload (Multipart Form-Data)**:
  - `image`: (Optional) The captured image file.
  - `video`: (Optional) A short video file showing the sign.
- **Returns**: 
  ```json
  {
    "status": "success",
    "sign_name": "A",
    "confidence": 98.5,
    "category": "Alphabets",
    "message": "Successfully detected: A"
  }
  ```

---

## 7. ✨ Experience Polish
### **GET /app/config**
- **Returns:** Daily tips, version checks, and featured content.

### **POST /user/feedback**
- **Payload:** `{ "user_id": 1, "message": "App is great!" }`
- **Returns:** `{ "status": "success" }`
