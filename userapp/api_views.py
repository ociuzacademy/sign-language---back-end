from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Tbl_User, Achievement, UserAchievement, Feedback
from adminapp.models import Category, Lesson
import random
from datetime import date, timedelta
from .serializers import CategorySerializer, LessonSerializer

class RegisterAPI(APIView):
    def post(self, request):
        name = request.data.get('name')
        email = request.data.get('email')
        password = request.data.get('password')
        phone = request.data.get('phone')
        
        if not all([name, email, password]):
            return Response({"error": "Missing fields"}, status=status.HTTP_400_BAD_REQUEST)
            
        if Tbl_User.objects.filter(email=email).exists():
            return Response({"error": "Email already registered"}, status=status.HTTP_400_BAD_REQUEST)
            
        user = Tbl_User.objects.create(
            username=name,
            email=email,
            password=password,
            phone=phone
        )
        
        return Response({
            "status": "success",
            "message": "User registered successfully",
            "token": f"mock_jwt_token_for_user_{user.id}",
            "userID": user.id,
            "user_id": str(user.id),
            "user_name": user.username,
            "user_email": user.email,
            "userProfile": {
                "id": user.id,
                "name": user.username,
                "email": user.email,
                "streak": 0,
                "xp": 0
            },
            "user": {
                "id": user.id,
                "name": user.username,
                "email": user.email,
                "streak": 0,
                "xp": 0
            },
            "data": {
                "id": user.id,
                "name": user.username,
                "email": user.email
            }
        }, status=status.HTTP_201_CREATED)

class LoginAPI(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        try:
            user = Tbl_User.objects.get(email=email, password=password)
            return Response({
                "status": "success",
                "message": "User logged in successfully",
                "token": f"mock_jwt_token_for_user_{user.id}",
                "user_id": str(user.id),
                "user_name": user.username,
                "user_email": user.email,
                "userProfile": {
                    "id": user.id,
                    "name": user.username,
                    "email": user.email,
                    "streak": user.current_streak,
                    "xp": user.total_xp
                },
                "user": {
                    "id": user.id,
                    "name": user.username,
                    "email": user.email,
                    "streak": user.current_streak,
                    "xp": user.total_xp
                }
            })
        except Tbl_User.DoesNotExist:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

class ValidateTokenAPI(APIView):
    def get(self, request):
        # Simulated validation
        return Response({"status": "valid"}, status=status.HTTP_200_OK)

class CategoryListAPI(APIView):
    def get(self, request):
        difficulty = request.query_params.get('difficulty')
        categories = Category.objects.all()
        
        if difficulty:
            # Only show categories that have quizzes of this difficulty
            categories = categories.filter(quiz__difficulty__iexact=difficulty).distinct()
            
        data = []
        for cat in categories:
            data.append({
                "id": cat.id,
                "title": cat.name,
                "icon_url": cat.image.url if cat.image else None,
                "progress_percentage": 0, # To be calculated
                "is_locked": False,
                "video": None # Dummy for Flutter
            })
        return Response(data)

class LessonListAPI(APIView):
    def get(self, request, category_id):
        lessons = Lesson.objects.filter(category_id=category_id)
        data = []
        for lesson in lessons:
            data.append({
                "id": lesson.id,
                "lesson_title": lesson.name,
                "type": "video", # Default
                "status": "active" # Default
            })
        return Response(data)

class LessonDetailAPI(APIView):
    def get(self, request, lesson_id):
        lesson = get_object_or_404(Lesson, id=lesson_id)
        return Response({
            "id": lesson.id,
            "title": lesson.name,
            "theory": lesson.description,
            "practice_tips": "Ensure transitions are smooth."
        })


class SubmitQuizAPI(APIView):
    def post(self, request, level_id):
        user_id = request.data.get('user_id')
        score = request.data.get('score', 0)
        time_taken = request.data.get('time_taken', 0)
        
        user = get_object_or_404(Tbl_User, id=user_id)
        
        # Calculate rewards
        xp_gained = score * 2
        gems_earned = score // 10
        user.total_xp += xp_gained
        user.gem_count += gems_earned
        user.today_xp += xp_gained
        user.save()
        
        return Response({
            "xp_gained": xp_gained,
            "gems_earned": gems_earned,
            "pass_status": score >= 50,
            "streak_bonus": 5 if user.current_streak > 0 else 0,
            "rank_change": "+2"
        })

class ModuleCompleteAPI(APIView):
    def post(self, request, category_id):
        return Response({
            "badge_earned_id": 1,
            "unlock_next_module_id": category_id + 1
        })

class UserVitalsAPI(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        user = get_object_or_404(Tbl_User, id=user_id)
        return Response({
            "current_streak": user.current_streak,
            "total_xp": user.total_xp,
            "gem_count": user.gem_count,
            "lives_remaining": user.lives_remaining
        })

class DailyCheckinAPI(APIView):
    def post(self, request):
        user_id = request.data.get('user_id')
        user = get_object_or_404(Tbl_User, id=user_id)
        
        today = date.today()
        if user.last_checkin == today:
            return Response({"message": "Already checked in", "streak_extended": False})
            
        if user.last_checkin == today - timedelta(days=1):
            user.current_streak += 1
        else:
            user.current_streak = 1
            
        user.last_checkin = today
        user.save()
        
        return Response({
            "streak_extended": True,
            "current_streak": user.current_streak
        })

class UserMilestonesAPI(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        user = get_object_or_404(Tbl_User, id=user_id)
        return Response({
            "progress": f"{user.today_xp}/{user.daily_xp_goal} XP today"
        })

class LeaderboardAPI(APIView):
    def get(self, request):
        users = Tbl_User.objects.order_by('-total_xp')[:10]
        data = []
        for i, user in enumerate(users):
            data.append({
                "rank": i + 1,
                "name": user.username,
                "xp": user.total_xp,
                "avatar_url": None
            })
        return Response(data)

class UserAchievementsAPI(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        achievements = Achievement.objects.all()
        user_ach_ids = UserAchievement.objects.filter(user_id=user_id).values_list('achievement_id', flat=True)
        
        data = []
        for ach in achievements:
            data.append({
                "id": ach.id,
                "title": ach.title,
                "description": ach.description,
                "is_unlocked": ach.id in user_ach_ids,
                "badge_url": ach.badge_image.url if ach.badge_image else None
            })
        return Response(data)

class VerifyGestureAPI(APIView):
    def post(self, request):
        lesson_id = request.data.get('expected_sign_id')
        landmarks = request.data.get('landmarks') 
        
        if not lesson_id or not landmarks:
            return Response({
                "is_correct": False,
                "accuracy_score": 0.0,
                "feedback_message": "Missing lesson_id or landmark data"
            }, status=status.HTTP_400_BAD_REQUEST)

        lesson = get_object_or_404(Lesson, id=lesson_id)
        
        if not lesson.landmark_data:
            return Response({
                "is_correct": False,
                "accuracy_score": 0.0,
                "feedback_message": "No reference data for this sign"
            })

        from ai_core.landmark_processor import LandmarkProcessor
        try:
            similarity = LandmarkProcessor.calculate_similarity(lesson.landmark_data, landmarks)
            is_correct = similarity >= 0.85
            
            return Response({
                "is_correct": is_correct,
                "accuracy_score": round(similarity, 2),
                "feedback_message": "Perfect!" if is_correct else "Try again, watch your finger placement."
            })
        except Exception as e:
            return Response({
                "is_correct": False, 
                "accuracy_score": 0.0, 
                "feedback_message": f"Error: {str(e)}"
            }, status=500)


class AppConfigAPI(APIView):
    def get(self, request):
        return Response({
            "daily_tip_text": "Keep your hands steady for better recognition.",
            "featured_video_url": "https://example.com/featured.mp4",
            "version_check_data": {"latest": "1.0.2", "min": "1.0.0"}
        })

class UserFeedbackAPI(APIView):
    def post(self, request):
        user_id = request.data.get('user_id')
        message = request.data.get('message')
        Feedback.objects.create(user_id=user_id, message=message)
        return Response({"status": "success"})

from adminapp.models import Quiz
from userapp.models import UserQuizAttempt
from .serializers import QuizSerializer

class QuizListAPI(APIView):
    def get(self, request):
        category_id = request.query_params.get('category_id')
        difficulty = request.query_params.get('difficulty')
        
        quizzes = Quiz.objects.all()
        if category_id:
            quizzes = quizzes.filter(category_id=category_id)
        if difficulty:
            quizzes = quizzes.filter(difficulty__iexact=difficulty)
            
        serializer = QuizSerializer(quizzes, many=True, context={'request': request})
        return Response(serializer.data)

class QuizDetailAPI(APIView):
    def get(self, request, quiz_id):
        quiz = get_object_or_404(Quiz, id=quiz_id)
        serializer = QuizSerializer(quiz, context={'request': request})
        return Response(serializer.data)

class SubmitQuizAttemptAPI(APIView):
    def post(self, request, quiz_id):
        user_id = request.data.get('user_id')
        score = request.data.get('score', 0)
        
        # Try to find the user, fallback to first user for demo/testing if not found
        try:
            if user_id:
                user = Tbl_User.objects.get(id=user_id)
            else:
                user = Tbl_User.objects.first()
        except (Tbl_User.DoesNotExist, ValueError):
            user = Tbl_User.objects.first()
            
        if not user:
             return Response({"status": "failed", "message": "No users found in database. Please register first."}, status=404)

        quiz = get_object_or_404(Quiz, id=quiz_id)
        
        total_questions = quiz.questions.count()
        
        attempt = UserQuizAttempt.objects.create(
            user=user,
            quiz=quiz,
            score=score,
            total_questions=total_questions
        )
        
        # Give rewards
        xp_gained = score * 5
        user.total_xp += xp_gained
        user.today_xp += xp_gained
        user.save()
        
        return Response({
            "status": "success",
            "attempt_id": attempt.id,
            "xp_gained": xp_gained,
            "current_xp": user.total_xp
        })

