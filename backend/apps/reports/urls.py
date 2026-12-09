from django.urls import path

from .views import ComplaintDetailView, ComplaintListCreateView, ComplaintStatusView

urlpatterns = [
    path("complaints", ComplaintListCreateView.as_view(), name="complaint-list-create"),
    path("complaints/<str:complaint_id>", ComplaintDetailView.as_view(), name="complaint-detail"),
    path("complaints/<str:complaint_id>/status", ComplaintStatusView.as_view(), name="complaint-status"),
]
