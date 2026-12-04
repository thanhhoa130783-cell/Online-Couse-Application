from django.shortcuts import get_object_or_404, redirect, render
from .models import Course, Enrollment, Question, Choice, Submission


def extract_answers(request):
    submitted_answers = []
    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST.getlist(key)
            for item in value:
                submitted_answers.append(int(item))
    return submitted_answers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.filter(course=course).order_by('-id').first()
    if enrollment is None:
        return redirect('onlinecourseapp:course_details', course_id=course.id)

    submission = Submission.objects.create(enrollment=enrollment)
    choice_ids = extract_answers(request)
    if choice_ids:
        choices = Choice.objects.filter(id__in=choice_ids)
        submission.choices.set(choices)
    submission.save()

    return redirect(
        'onlinecourseapp:show_exam_result',
        course_id=course.id,
        submission_id=submission.id,
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list('id', flat=True))

    questions = Question.objects.filter(course=course)
    total_score = 0.0
    max_score = 0.0
    question_results = []

    for question in questions:
        max_score += question.grade
        passed = question.is_get_score(selected_ids)
        earned = question.grade if passed else 0.0
        total_score += earned
        question_results.append({
            'question': question,
            'passed': passed,
            'earned': earned,
            'selected_ids': selected_ids,
        })

    score_percentage = int(round((total_score / max_score) * 100)) if max_score > 0 else 0

    context = {
        'course': course,
        'submission': submission,
        'selected_ids': selected_ids,
        'question_results': question_results,
        'total_score': total_score,
        'max_score': max_score,
        'grade': score_percentage,
    }
    return render(request, 'onlinecourseapp/exam_result_bootstrap.html', context)
