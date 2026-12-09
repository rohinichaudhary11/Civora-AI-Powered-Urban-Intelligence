from django.urls import path

from .views import KnowledgeDocumentCreateView, KnowledgeDocumentDeleteView, KnowledgeDocumentReindexView, KnowledgeSearchView, KnowledgeUploadView

urlpatterns = [
    path("knowledge/documents", KnowledgeDocumentCreateView.as_view(), name="knowledge-create"),
    path("knowledge/upload", KnowledgeUploadView.as_view(), name="knowledge-upload"),
    path("knowledge/documents/<str:document_id>", KnowledgeDocumentDeleteView.as_view(), name="knowledge-delete"),
    path("knowledge/documents/<str:document_id>/reindex", KnowledgeDocumentReindexView.as_view(), name="knowledge-reindex"),
    path("knowledge/search", KnowledgeSearchView.as_view(), name="knowledge-search"),
]
