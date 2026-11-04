from django.shortcuts import render

# Create your views here.


def about(request):
    """About page view."""
    template = 'pages/about.html'
    return render(request, template)


def rules(request):
    """Rules page view."""
    template = 'pages/rules.html'
    return render(request, template)
