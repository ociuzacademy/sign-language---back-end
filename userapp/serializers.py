from .models import *
from rest_framework import serializers
from adminapp.models import *
from .models import Tbl_User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tbl_User
        fields='__all__'

class UserLoginSerializer(serializers.ModelSerializer):
    class Meta:
        model=Tbl_User
        fields=['email','password']

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tbl_User
        fields = ['username', 'email', 'phone']

class UserEditProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tbl_User
        fields = ['username', 'email', 'phone','address','place']

class CategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    lesson_count = serializers.SerializerMethodField()

    video = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'image', 'video', 'lesson_count']

    def get_lesson_count(self, obj):
        return obj.lessons.count()

    def get_image(self, obj):
        return obj.image.url if obj.image else None

    def get_video(self, obj):
        return None

class LessonSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    video = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = ['id', 'name', 'description', 'image', 'video', 'landmark_data']

    def get_image(self, obj):
        return obj.image.url if obj.image else None

    def get_video(self, obj):
        return obj.image.url if obj.image else None

class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer']

class QuizOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizOption
        fields = ['id', 'text', 'is_correct', 'image']

class QuizQuestionSerializer(serializers.ModelSerializer):
    options = QuizOptionSerializer(many=True, read_only=True)

    class Meta:
        model = QuizQuestion
        fields = ['id', 'text', 'image', 'options']

class QuizSerializer(serializers.ModelSerializer):
    questions = QuizQuestionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'description', 'difficulty', 'questions', 'created_at']

class SurveyOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SurveyOption
        fields = ['id', 'text']

class SurveyQuestionSerializer(serializers.ModelSerializer):
    options = SurveyOptionSerializer(many=True, read_only=True)

    class Meta:
        model = SurveyQuestion
        fields = ['id', 'text', 'question_type', 'options']

class SurveySerializer(serializers.ModelSerializer):
    questions = SurveyQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Survey
        fields = ['id', 'title', 'description', 'questions', 'created_at']
