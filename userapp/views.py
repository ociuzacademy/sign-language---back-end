from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.response import Response
from rest_framework import status, viewsets, generics
from rest_framework.views import APIView
from rest_framework.decorators import api_view
from adminapp.models import *
from .models import *
from .serializers import *
from .permissions import HasAPIKey
from ai_core.landmark_processor import LandmarkProcessor
import os
from django.conf import settings
from django.http import FileResponse

class UserRegistrationView(viewsets.ModelViewSet):
    queryset = Tbl_User.objects.all()
    serializer_class = UserSerializer
    http_method_names = ['post']

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            response_data = {
                "status": "success",
                "message": "User created successfully",
                "data": serializer.data
            }
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            response_data = {
                "status": "failed",
                "message": "Invalid Details",
                "errors": serializer.errors,
                "data": request.data
            }
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = request.data.get('email')
            password = request.data.get('password')

            try:
                user = Tbl_User.objects.get(email=email)

                if password == user.password:
                    request.session['id'] = user.id
                    return Response({
                        "status": "success",
                        "message": "User logged in successfully",
                        "user_id": str(user.id),
                        "user_email":user.email,
                        "user_password":user.password,
                        "user_name":user.username
                    }, status=status.HTTP_200_OK)
                else:
                    return Response({"status": "failed", "message": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
            except Tbl_User.DoesNotExist:
                return Response({"status": "failed", "message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response({"status": "failed", "message": "Invalid input"}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def view_profile(request, user_id):
    try:
        user = Tbl_User.objects.get(id=user_id)
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)
    except Tbl_User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

@api_view(['PATCH'])
def update_profile(request, user_id):
    try:
        user = Tbl_User.objects.get(id=user_id)
    except Tbl_User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = UserEditProfileSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class AllLessonsView(generics.ListAPIView):
    serializer_class = LessonSerializer

    def get_queryset(self):
        queryset = Lesson.objects.select_related('category').all()
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        return queryset

class LessonByCategoryView(generics.ListAPIView):
    serializer_class = LessonSerializer

    def get_queryset(self):
        category_id = self.kwargs.get('category_id')
        return Lesson.objects.filter(category_id=category_id).select_related('category')

class FAQListView(generics.ListAPIView):
    queryset = FAQ.objects.all()
    serializer_class = FAQSerializer

class AIModelDownloadView(APIView):
    permission_classes = [HasAPIKey]

    def get(self, request):
        file_type = request.query_params.get('type', 'model')
        
        if file_type == 'labels':
            path = os.path.join(settings.BASE_DIR, 'models', 'labels.txt')
            if os.path.exists(path):
                return FileResponse(open(path, 'rb'), content_type='text/plain')
        elif file_type == 'sentence_model':
            path = os.path.join(settings.BASE_DIR, 'models', 'sign_language_sentence_model.tflite')
            if os.path.exists(path):
                return FileResponse(open(path, 'rb'), content_type='application/octet-stream')
        else:
            path = os.path.join(settings.BASE_DIR, 'models', 'sign_language_model.tflite')
            if os.path.exists(path):
                return FileResponse(open(path, 'rb'), content_type='application/octet-stream')
        
        return Response({"error": "File not found"}, status=status.HTTP_404_NOT_FOUND)

class ValidateSignView(APIView):
    permission_classes = [HasAPIKey]
    
    def post(self, request):
        lesson_id = request.data.get('lesson_id')
        user_landmarks = request.data.get('landmarks')

        if not lesson_id or not user_landmarks:
            return Response({"status": "failed", "message": "lesson_id and landmarks required"}, status=400)

        lesson = get_object_or_404(Lesson, id=lesson_id)
        
        if not lesson.landmark_data:
            return Response({"status": "failed", "message": "No reference AI data"}, status=404)

        try:
            similarity = LandmarkProcessor.calculate_similarity(lesson.landmark_data, user_landmarks)
            passed = similarity >= 0.85
            return Response({"status": "success", "similarity_score": round(similarity * 100, 2), "passed": passed})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)

class DetectSignView(APIView):
    permission_classes = [HasAPIKey]
    
    def post(self, request):
        has_image = 'image' in request.FILES
        if not has_image:
            return Response({"status": "failed", "message": "No media provided"}, status=400)
            
        try:
            image_bytes = request.FILES['image'].read()
            user_landmarks = LandmarkProcessor.extract_landmarks(image_bytes)

            if not user_landmarks:
                return Response({"status": "failed", "message": "No hand detected"}, status=200)
                
            prediction_res = LandmarkProcessor.classify_sign(user_landmarks)
            
            if prediction_res and prediction_res.get('confidence', 0) > 0.85:
                return Response({"status": "success", "sign_name": prediction_res['sign_name'], "confidence": round(prediction_res['confidence'] * 100, 2)})

            return Response({"status": "failed", "message": "Sign not recognized."})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)
