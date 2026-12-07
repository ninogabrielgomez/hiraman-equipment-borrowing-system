from django.contrib.auth.decorators import login_required
from django.shortcuts import render


# Shows the dashboard (home page). Only logged-in staff can see it.
# The summary cards and tables are added in Phase 5.
@login_required
def dashboard(request):
    return render(request, "dashboard/index.html")
