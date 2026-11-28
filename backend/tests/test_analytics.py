from app.analytics import pdf_report

def test_pdf_report_has_pdf_signature():
    class EmptyDb:
        def scalars(self, _query):
            return self
        def all(self):
            return []
    assert pdf_report(EmptyDb(), "Meerut").startswith(b"%PDF")
