try:
    from langchain.chains import create_retrieval_chain
    import langchain
    print(f"✅ Langchain Core v{langchain.__version__} terdeteksi!")
except ImportError as e:
    print(f"❌ Masih ada error: {e}")