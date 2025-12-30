"""Test script for PDF Q&A services."""
import sys
from opensearch_client import OpenSearchClient
from qa_service import QAService


def test_opensearch_connection():
    """Test OpenSearch connection."""
    print("🔍 Testing OpenSearch connection...")
    try:
        client = OpenSearchClient()
        stats = client.get_index_stats()
        print(f"✅ OpenSearch connected successfully!")
        print(f"   Index: {stats['index_name']}")
        print(f"   Documents: {stats['document_count']}")
        return True
    except Exception as e:
        print(f"❌ OpenSearch connection failed: {e}")
        return False


def test_qa_service():
    """Test QA service."""
    print("\n💬 Testing QA service...")
    try:
        qa = QAService()
        print("✅ QA service initialized successfully!")
        
        # Test with a simple question
        test_question = "文档的主要内容是什么？"
        print(f"\n📝 Testing question: {test_question}")
        result = qa.answer_question(test_question)
        
        print(f"✅ Answer received!")
        print(f"   Answer: {result['answer'][:200]}...")
        print(f"   Sources: {len(result['sources'])} chunks retrieved")
        return True
    except Exception as e:
        print(f"❌ QA service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("🧪 Running service tests...\n")
    
    # Test OpenSearch
    opensearch_ok = test_opensearch_connection()
    
    if not opensearch_ok:
        print("\n⚠️  OpenSearch connection failed. Please check your configuration.")
        print("   Make sure OpenSearch is running and configured correctly.")
        sys.exit(1)
    
    # Test QA service
    qa_ok = test_qa_service()
    
    if qa_ok:
        print("\n✅ All tests passed!")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()

