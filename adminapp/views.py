from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count
from django.views.decorators.http import require_POST
import base64
from django.core.files.base import ContentFile

from .models import *
from ai_core.landmark_processor import LandmarkProcessor
from userapp.models import UserQuizAttempt

def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        try:
            admin = Admin.objects.get(username=username, password=password)
            request.session["admin_id"] = admin.id
            return redirect("admin_index")
        except Admin.DoesNotExist:
            return render(request, "login_view.html", {"error": "Invalid credentials"})
    return render(request, "login_view.html")

def admin_index(request):
    return render(request, 'admin_index.html')

def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        image = request.FILES.get('image')
        number = request.POST.get('number')
        description = request.POST.get('description')
        if number == '': number = None
        Category.objects.create(name=name, image=image, number=number, description=description)
        messages.success(request, 'Category added successfully!')
        return redirect('add_category')
    return render(request, 'add_category.html')

def category_list(request):
    categories = Category.objects.all().order_by('name')
    return render(request, 'category_list.html', {'categories': categories})

def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.name = request.POST.get('name')
        if 'image' in request.FILES: category.image = request.FILES['image']
        number_value = request.POST.get('number')
        category.number = int(number_value) if number_value else None
        category.description = request.POST.get('description')
        category.save()
        messages.success(request, f'Category "{category.name}" updated successfully!')
        return redirect('category_list')
    return render(request, 'category_update.html', {'category': category})

def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category_name = category.name
        category.delete()
        messages.success(request, f'Category "{category_name}" deleted successfully!')
        return redirect('category_list')
    return render(request, 'category_confirm_delete.html', {'category': category})

def add_lesson(request):
    pre_selected_category_id = request.GET.get('category_id')
    
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            description = request.POST.get('description')
            category_id = request.POST.get('category_id') # From hidden field
            
            if not name or not description:
                raise ValueError("Name and description are required")

            if not request.FILES.get('image'):
                raise ValueError("An image demonstration must be provided")

            category = None
            if category_id and category_id.isdigit():
                category = Category.objects.filter(id=category_id).first()

            lesson = Lesson(name=name, description=description, category=category)
            if 'image' in request.FILES: lesson.image = request.FILES['image']
            if 'icon' in request.FILES: lesson.icon = request.FILES['icon']
            lesson.save()
            
            messages.success(request, 'Lesson created successfully!')
            # If we had a category, redirect back to that category list
            if category_id:
                return redirect(f'/lessons-list/?category={category_id}')
            return redirect('lesson_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return render(request, 'lessons.html', {'pre_selected_category_id': category_id})
            
    return render(request, 'lessons.html', {'pre_selected_category_id': pre_selected_category_id})

def lesson_list(request):
    category_id = request.GET.get('category')
    selected_category = None
    uncategorized_count = Lesson.objects.filter(category__isnull=True).count()
    
    if category_id:
        if category_id == 'none':
            lessons = Lesson.objects.filter(category__isnull=True)
            selected_category = {'name': 'Uncategorized', 'id': 'none'}
        else:
            lessons = Lesson.objects.filter(category_id=category_id).select_related('category')
            selected_category = get_object_or_404(Category, id=category_id)
    else:
        lessons = Lesson.objects.all().select_related('category')
        
    return render(request, 'lesson_list.html', {
        'lessons': lessons, 
        'categories': Category.objects.all(), 
        'selected_category': selected_category,
        'uncategorized_count': uncategorized_count
    })

def delete_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    if request.method == 'POST':
        try:
            lesson.delete()
            messages.success(request, 'Lesson deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting lesson: {str(e)}')
    return redirect('lesson_list')

def edit_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    if request.method == 'POST':
        try:
            lesson.name = request.POST.get('name')
            lesson.description = request.POST.get('description')
            lesson.category_id = request.POST.get('category')
            if 'image' in request.FILES: lesson.image = request.FILES['image']
            if 'icon' in request.FILES: lesson.icon = request.FILES['icon']
            lesson.save()
            messages.success(request, 'Lesson updated successfully!')
            return redirect('lesson_list')
        except Exception as e:
            messages.error(request, f'Error updating lesson: {str(e)}')
            return redirect('edit_lesson', lesson_id=lesson_id)
    return render(request, 'edit_lesson.html', {'lesson': lesson, 'categories': Category.objects.all()})

def get_lessons(request, category_id):
    try:
        lessons = Lesson.objects.filter(category_id=category_id)
        data = {'status': 'success', 'lessons': [{'id': lesson.id, 'name': lesson.name} for lesson in lessons]}
    except Exception as e:
        data = {'status': 'error', 'message': str(e)}
    return JsonResponse(data)

def detect_sign_admin(request):
    if request.method == "POST":
        try:
            image_bytes = None
            if 'image_base64' in request.POST:
                format, imgstr = request.POST['image_base64'].split(';base64,')
                image_bytes = base64.b64decode(imgstr)
            elif 'image' in request.FILES:
                image_bytes = request.FILES['image'].read()
            if not image_bytes:
                return JsonResponse({"status": "failed", "message": "No image provided."})
            user_landmarks = LandmarkProcessor.extract_landmarks(image_bytes)
            if not user_landmarks:
                return JsonResponse({"status": "failed", "message": "No hand detected."})
                
            prediction_res = LandmarkProcessor.classify_sign(user_landmarks)
            if prediction_res and prediction_res.get('confidence', 0) > 0.85:
                return JsonResponse({"status": "success", "sign_name": prediction_res['sign_name'], "confidence": f"{prediction_res['confidence'] * 100:.1f}%", "category": "AI Classifier", "message": f"AI Detected: {prediction_res['sign_name']}"})

            lessons = Lesson.objects.exclude(landmark_data__isnull=True).exclude(landmark_data=[])
            best_match, max_similarity = None, 0
            for lesson in lessons:
                similarity = LandmarkProcessor.calculate_similarity(lesson.landmark_data, user_landmarks)
                if similarity > max_similarity:
                    max_similarity, best_match = similarity, lesson
            if best_match and max_similarity >= 0.80:
                return JsonResponse({"status": "success", "sign_name": best_match.name, "confidence": f"{max_similarity * 100:.1f}%", "category": best_match.category.name, "message": f"Detected: {best_match.name}"})
            else:
                return JsonResponse({"status": "failed", "message": f"Sign not recognized. Closest: {best_match.name if best_match else 'None'}"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})
    return render(request, "detect_sign_admin.html")

def faq_list(request):
    faqs = FAQ.objects.all()
    return render(request, "admin_faq_list.html", {"faqs": faqs})

def add_faq(request):
    if request.method == "POST":
        FAQ.objects.create(question=request.POST.get("question"), answer=request.POST.get("answer"))
        return redirect("faq_list")
    return render(request, "admin_faq_form.html", {"action": "Add"})

def edit_faq(request, faq_id):
    faq = get_object_or_404(FAQ, id=faq_id)
    if request.method == "POST":
        faq.question = request.POST.get("question")
        faq.answer = request.POST.get("answer")
        faq.save()
        return redirect("faq_list")
    return render(request, "admin_faq_form.html", {"faq": faq, "action": "Edit"})

def delete_faq(request, faq_id):
    faq = get_object_or_404(FAQ, id=faq_id)
    faq.delete()
    return redirect("faq_list")

# Quiz and Survey Management

def unified_quiz_list(request):
    surveys = Survey.objects.all().annotate(q_count=Count('questions'))
    quizzes = Quiz.objects.all().annotate(q_count=Count('questions'))
    return render(request, 'unified_quiz_list.html', {
        'surveys': surveys,
        'sign_quizzes': quizzes
    })

def create_quiz(request):
    if request.method == 'POST':
        title = request.POST.get('quiz_title')
        description = request.POST.get('description', '')
        difficulty = request.POST.get('difficulty', 'easy')
        category_id = request.POST.get('category')
        
        category = None
        if category_id:
            category = get_object_or_404(Category, id=category_id)
            
        quiz = Quiz.objects.create(
            title=title, 
            description=description, 
            difficulty=difficulty,
            category=category
        )
        # Redirect to a page to add questions to this new quiz
        request.session['quiz_id'] = quiz.id
        return redirect('select_quiz_questions')
        
    categories = Category.objects.all()
    return render(request, 'create_quiz.html', {'categories': categories})

def delete_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    if request.method == 'POST':
        quiz.delete()
        messages.success(request, 'Quiz deleted successfully!')
    return redirect('unified_quiz_list')

def select_quiz_questions(request, quiz_id=None):
    if not quiz_id:
        quiz_id = request.session.get('quiz_id')
    if not quiz_id:
        return redirect('create_quiz')
        
    request.session['quiz_id'] = quiz_id # Re-establish session
    quiz = get_object_or_404(Quiz, id=quiz_id)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_question':
            text = request.POST.get('text', '')
            image = request.FILES.get('image')
            correct_option = int(request.POST.get('correct_option', 1))

            question = QuizQuestion.objects.create(
                quiz=quiz, text=text, image=image
            )

            for i in range(1, 5):
                opt_text = request.POST.get(f'option_{i}', '')
                is_correct = (i == correct_option)
                if opt_text:  # Simple implementation, option text required
                    QuizOption.objects.create(
                        question=question,
                        text=opt_text,
                        is_correct=is_correct
                    )
            messages.success(request, 'Question added successfully!')
        
        elif action == 'finish':
            if 'quiz_id' in request.session:
                del request.session['quiz_id']
            messages.success(request, 'Quiz setup completed!')
            return redirect('unified_quiz_list')

    questions = quiz.questions.all().prefetch_related('options')
    return render(request, 'select_quiz_questions.html', {'quiz': quiz, 'questions': questions})

def add_question(request):
    if request.method == "POST":
        survey_title = request.POST.get("survey_title")
        category_id = request.POST.get("category")

        if not survey_title:
            messages.error(request, 'Survey Title is required.')
            return redirect('add_question')

        survey = Survey.objects.create(
            title=survey_title,
            category_id=category_id if category_id else None
        )

        question_count = 1
        while f"text_{question_count}" in request.POST:
            text = request.POST.get(f"text_{question_count}", "")
            
            if not text:
                question_count += 1
                continue

            question = SurveyQuestion.objects.create(
                survey=survey,
                text=text,
                question_type='choice'
            )

            for i in range(1, 5):
                option_text = request.POST.get(f"option_text_{question_count}_{i}", "")
                if option_text:
                    SurveyOption.objects.create(
                        question=question,
                        text=option_text
                    )

            question_count += 1

        messages.success(request, "Survey added successfully!")
        return redirect("unified_quiz_list")

    categories = Category.objects.all()
    return render(request, "survey_form.html", {
        "categories": categories,
    })

def get_questions_by_level(request, level_id):
    return JsonResponse({"status": "error", "message": "Levels are deprecated"})

def view_all_levels(request):
    return redirect('unified_quiz_list')

def view_level_details(request, level_id):
    return redirect('unified_quiz_list')

def view_quiz_attempts(request):
    attempts = UserQuizAttempt.objects.all().select_related('user', 'quiz').order_by('-completed_at')
    return render(request, 'quiz_attempts.html', {'attempts': attempts})

def survey_form(request):
    return HttpResponse("Survey form functionality goes here.")

def survey_list(request):
    return redirect('unified_quiz_list')

def survey_detail(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id)
    questions = survey.questions.all().prefetch_related('options')
    return render(request, 'survey_detail.html', {
        'survey': survey,
        'questions': questions
    })

@require_POST
def survey_delete(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id)
    survey.delete()
    messages.success(request, 'Survey deleted successfully!')
    return redirect('unified_quiz_list')

def manage_levels(request):
    return redirect('unified_quiz_list')

def edit_level(request, level_id):
    return redirect('unified_quiz_list')

def delete_level(request, level_id):
    return redirect('unified_quiz_list')

def capture_lesson_landmarks(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    try:
        image_bytes = None
        if 'image' in request.FILES:
            image_bytes = request.FILES['image'].read()
        elif lesson.image:
            image_bytes = lesson.image.read()
            
        if not image_bytes:
            return JsonResponse({"status": "failed", "message": "No image available."})
            
        landmarks = LandmarkProcessor.extract_landmarks(image_bytes)
        if not landmarks:
            return JsonResponse({"status": "failed", "message": "No hand detected in the image."})
            
        lesson.landmark_data = landmarks
        lesson.save()
        return JsonResponse({"status": "success", "message": "AI Data Captured successfully."})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})
