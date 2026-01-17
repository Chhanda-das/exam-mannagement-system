# exams/templatetags/result_filters.py
from django import template

register = template.Library()

@register.filter
def result_for_exam(results_qs, exam):
    """
    Given a QuerySet (or list) of Result and an exam instance,
    return the first matching Result or None.

    Usage in template:
      {% with res=results|result_for_exam:exam %}
    """
    if not results_qs:
        return None

    # If QuerySet, use filter for efficiency
    try:
        return results_qs.filter(exam=exam).first()
    except Exception:
        # fallback for lists
        for r in results_qs:
            if getattr(r, 'exam', None) and r.exam.id == getattr(exam, 'id', None):
                return r
    return None
