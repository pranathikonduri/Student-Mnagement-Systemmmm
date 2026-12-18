from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm
from .models import Student


@login_required
def dashboard(request):
    search_query = request.GET.get('q', '').strip()
    students = Student.objects.all()
    if search_query:
        students = students.filter(
            Q(student_name__icontains=search_query)
            | Q(roll_number__icontains=search_query)
        )
    students = students.order_by('student_name')
    return render(
        request,
        'students/dashboard.html',
        {
            'students': students,
            'total_students': Student.objects.count(),
            'search_query': search_query,
        },
    )


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, 'students/student_detail.html', {'student': student})


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'{student.student_name} was updated successfully.',
            )
            return redirect('dashboard')
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        'students/student_form.html',
        {
            'form': form,
            'page_title': f'Edit {student.student_name}',
            'submit_label': 'Save changes',
        },
    )


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student_name = student.student_name
        student.delete()
        messages.success(
            request,
            f'{student_name} was deleted successfully.',
        )
        return redirect('dashboard')

    return render(
        request,
        'students/student_confirm_delete.html',
        {'student': student},
    )


@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(
                request,
                f'{student.student_name} was registered successfully.',
            )
            return redirect('dashboard')
    else:
        form = StudentForm()

    return render(
        request,
        'students/student_form.html',
        {
            'form': form,
            'page_title': 'Register a student',
            'submit_label': 'Add student',
        },
    )
