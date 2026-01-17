from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
import json
from django.contrib import messages

from .models import Exam, Question, Result
from .forms import StudentRegistrationForm


# ------------------------
# Student Dashboard
# ------------------------
@login_required
def student_dashboard(request):
    exams = Exam.objects.all().order_by('date')

    # load results for this student (used by template)
    results = Result.objects.filter(student=request.user).select_related('exam')
    results_dict = {str(r.exam.id): r for r in results}  # optional, can keep

    return render(request, 'exams/student_dashboard.html', {
        'exams': exams,
        'results_dict': results_dict,
        'results': results,   # important: pass the queryset
    })




# ------------------------
# Register (sign up)
# ------------------------
def register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()  # creates new User
            login(request, user)  # auto login after signup
            messages.success(request, "Registration successful. Welcome!")
            return redirect('home')  # dashboard route
    else:
        form = StudentRegistrationForm()
    return render(request, 'exams/register.html', {'form': form})


# ------------------------
# Take Exam
# ------------------------
# ------------------------
# Take Exam (Auto-grading)
# ------------------------
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Exam, Question, Result


@login_required
def take_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    questions = Question.objects.filter(exam=exam)

    # ✅ Check if this student already has a result for this exam
    existing_result = Result.objects.filter(student=request.user, exam=exam).first()
    if existing_result:
        # 🚫 If exam was cancelled, block further attempts
        if existing_result.status == "Cancelled":
            messages.error(request, f"⚠️ You cannot retake '{exam.title}'. It was cancelled previously due to rule violation.")
            return redirect('student_dashboard')

        # 🚫 If already passed or failed, prevent retake
        elif existing_result.status in ["Passed", "Failed"]:
            messages.info(request, f"✅ You have already completed '{exam.title}'. Check your results.")
            return redirect('view_results')

    # ✅ Handle exam submission
    if request.method == 'POST':
        total_questions = questions.count()

        # Safety check: no questions
        if total_questions == 0:
            messages.error(request, "⚠️ This exam has no questions.")
            return redirect('student_dashboard')

        correct_answers = 0
        for q in questions:
            selected = request.POST.get(str(q.id))
            if selected and selected == q.correct_option:
                correct_answers += 1

        # ✅ Calculate percentage
        score = round((correct_answers / total_questions) * 100, 2)

        # ✅ Determine pass/fail
        passing_mark = 40
        status = 'Passed' if score >= passing_mark else 'Failed'

        # ✅ Save or update result
        Result.objects.update_or_create(
            student=request.user,
            exam=exam,
            defaults={
                'score': score,
                'status': status,
                'date_taken': timezone.now(),
            }
        )

        # ✅ Flash message
        if status == 'Passed':
            messages.success(request, f"🎉 You passed '{exam.title}' with {score}%.")
        else:
            messages.warning(request, f"❌ You failed '{exam.title}' with {score}%.")

        return redirect('view_results')

    # Render exam page
    return render(request, 'exams/take_exam.html', {'exam': exam, 'questions': questions})

# ------------------------
# Cancel Exam (AJAX / JSON)
# ------------------------
# ------------------------
# Cancel Exam (with flash + redirect)
# ------------------------


@require_POST
@login_required
def cancel_exam(request):
    try:
        data = json.loads(request.body or '{}')
        exam_id = data.get('exam_id')
        reason = data.get('reason', 'Exam cancelled manually')

        if not exam_id:
            return JsonResponse({'error': 'exam_id required'}, status=400)

        exam = get_object_or_404(Exam, id=exam_id)

        # ✅ Save / update result as Cancelled
        Result.objects.update_or_create(
            student=request.user,
            exam=exam,
            defaults={
                'score': 0,
                'status': 'Cancelled',
                'date_taken': timezone.now()
            }
        )

        # ✅ Store flash message (visible after redirect)
        messages.error(request, f"⚠️ Your exam '{exam.title}' was cancelled. Reason: {reason}")

        # ✅ Redirect handled on frontend
        return JsonResponse({'redirect': True, 'url': '/dashboard/'})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# ------------------------
# View Results
# ------------------------
@login_required
def view_results(request):
    results = Result.objects.filter(student=request.user).order_by('-date_taken')
    return render(request, 'exams/view_results.html', {'results': results})
    
