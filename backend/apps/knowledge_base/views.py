from pathlib import Path

from rest_framework.response import Response
from rest_framework.views import APIView

from services.rag.knowledge import delete_document, ingest_document, reindex_document, search_knowledge

from .models import KnowledgeDocument
from .serializers import KnowledgeDocumentCreateSerializer, KnowledgeDocumentSerializer, KnowledgeSearchSerializer


class KnowledgeDocumentCreateView(APIView):
    def get(self, request):
        return Response(KnowledgeDocumentSerializer(KnowledgeDocument.objects.order_by("-created_at"), many=True).data)

    def post(self, request):
        serializer = KnowledgeDocumentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        document = ingest_document(**serializer.validated_data)
        return Response(KnowledgeDocumentSerializer(document).data, status=201)


class KnowledgeUploadView(APIView):
    def post(self, request):
        upload = request.FILES.get("file")
        if upload is None or not upload.name:
            return Response({"detail": "A filename is required"}, status=400)
        if upload.size > 10 * 1024 * 1024:
            return Response({"detail": "Document exceeds the 10 MB limit"}, status=413)
        try:
            from services.rag.document import extract_upload

            content, page_chunks = extract_upload(upload.name, upload.read())
        except (ValueError, UnicodeDecodeError) as error:
            return Response({"detail": str(error)}, status=400)
        if len(content.strip()) < 20:
            return Response({"detail": "Document contains insufficient readable text"}, status=400)
        document = ingest_document(Path(upload.name).stem, request.data.get("organisation", "Uploaded source"), request.data.get("category", "Reference document"), content, request.data.get("source_url"), request.data.get("verification_status", "Unverified"), page_chunks)
        return Response(KnowledgeDocumentSerializer(document).data, status=201)


class KnowledgeDocumentDeleteView(APIView):
    def delete(self, request, document_id):
        document = KnowledgeDocument.objects.filter(id=document_id).first()
        if document is None:
            return Response({"detail": "Knowledge document not found"}, status=404)
        delete_document(document)
        return Response({"status": "deleted", "document_id": document_id})


class KnowledgeDocumentReindexView(APIView):
    def post(self, request, document_id):
        try:
            reindex_document(document_id)
        except ValueError as error:
            return Response({"detail": str(error)}, status=404)
        except Exception:
            return Response({"detail": "Knowledge indexing is temporarily unavailable"}, status=503)
        return Response({"status": "reindexed", "document_id": document_id, "retrieval_method": "qdrant-semantic"})


class KnowledgeSearchView(APIView):
    def post(self, request):
        serializer = KnowledgeSearchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            return Response(search_knowledge(**serializer.validated_data))
        except Exception:
            return Response({"detail": "Knowledge retrieval is temporarily unavailable"}, status=503)
