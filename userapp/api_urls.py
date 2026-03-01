from django.urls import path
from .api_views import *

urlpatterns = [
    # Identity & Access
    path('auth/register', RegisterAPI.as_view()),
    path('auth/login', LoginAPI.as_view()),
    path('auth/validate-token', ValidateTokenAPI.as_view()),
    
    # Learning Architecture
    path('categories', CategoryListAPI.as_view()),
    path('categories/<int:category_id>/lessons', LessonListAPI.as_view()),
    path('lessons/<int:lesson_id>', LessonDetailAPI.as_view()),
    
    # Quizzes & Mastery (Simplified for now)
    path('modules/<int:id>/complete', ModuleCompleteAPI.as_view()),
    path('quizzes', QuizListAPI.as_view()),
    path('quizzes/<int:quiz_id>', QuizDetailAPI.as_view()),
    path('quizzes/<int:quiz_id>/submit', SubmitQuizAttemptAPI.as_view()),
    
    # User Vitality & Streaks
    path('user/vitals', UserVitalsAPI.as_view()),
    path('user/daily-checkin', DailyCheckinAPI.as_view()),
    path('user/milestones', UserMilestonesAPI.as_view()),
    
    # Social & Competition
    path('leaderboard', LeaderboardAPI.as_view()),
    path('user/achievements', UserAchievementsAPI.as_view()),
    
    # AI Vision Engine
    path('ai/verify-gesture', VerifyGestureAPI.as_view()),
    
    # Experience Polish
    path('app/config', AppConfigAPI.as_view()),
    path('user/feedback', UserFeedbackAPI.as_view()),
]
