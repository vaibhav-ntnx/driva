"""
Test script for NAI Integration
Tests the NAI client and server integration
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_nai_client():
    """Test NAI client directly"""
    print("=" * 60)
    print("Testing NAI Client Integration")
    print("=" * 60)
    
    from nai_integration import NAIClient
    
    client = NAIClient()
    
    print(f"\nNAI Client Configuration:")
    print(f"  Base URL: {client.base_url}")
    print(f"  Model: {client.model}")
    print(f"  API Key: {'*' * 20 if client.api_key else 'NOT SET'}")
    
    if not client.api_key:
        print("\n⚠️  WARNING: NAI_API_KEY not set in environment variables")
        print("   Please set NAI_API_KEY in your .env file to test the integration")
        return
    
    try:
        print("\n📤 Sending test request to NAI...")
        response = await client.get_inference(
            prompt="Explain Deep Neural Networks in simple terms",
            context={"application": "DRIVA", "purpose": "testing"},
            max_tokens=256
        )
        
        print("\n✅ Successfully received response from NAI!")
        print(f"\nModel: {response['model']}")
        print(f"Finish Reason: {response['finish_reason']}")
        print(f"\nGenerated Text:")
        print("-" * 60)
        print(response['text'])
        print("-" * 60)
        
        if response.get('usage'):
            print(f"\nToken Usage:")
            print(f"  {response['usage']}")
        
    except Exception as e:
        print(f"\n❌ Error testing NAI client: {str(e)}")
    finally:
        await client.close()
        print("\n✅ NAI client closed")


async def test_server_integration():
    """Test server integration with config-based AI provider selection"""
    print("\n" + "=" * 60)
    print("Testing Server Integration")
    print("=" * 60)
    
    from config import get_settings
    
    settings = get_settings()
    
    print(f"\nServer Configuration:")
    print(f"  AI Provider: {settings.ai_provider}")
    print(f"  App Host: {settings.app_host}")
    print(f"  App Port: {settings.app_port}")
    
    if settings.ai_provider.lower() == "nai":
        print(f"\n  NAI Configuration:")
        print(f"    Base URL: {settings.nai_base_url}")
        print(f"    Model: {settings.nai_model}")
        print(f"    API Key: {'*' * 20 if settings.nai_api_key else 'NOT SET'}")
    else:
        print(f"\n  Together AI Configuration:")
        print(f"    Base URL: {settings.together_ai_base_url}")
        print(f"    Model: {settings.together_ai_model}")
        print(f"    API Key: {'*' * 20 if settings.together_ai_api_key else 'NOT SET'}")
    
    print("\n✅ Server configuration loaded successfully")
    print("\n💡 To switch AI providers, set AI_PROVIDER in your .env file:")
    print("   - AI_PROVIDER=together_ai  (use Together AI)")
    print("   - AI_PROVIDER=nai          (use Nutanix AI)")


async def main():
    """Main test function"""
    print("\n🚀 Starting NAI Integration Tests\n")
    
    # Test 1: Direct NAI client test
    await test_nai_client()
    
    # Test 2: Server configuration test
    await test_server_integration()
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)
    
    print("\n📝 Next Steps:")
    print("   1. Set NAI_API_KEY in your .env file")
    print("   2. Set AI_PROVIDER=nai in your .env file")
    print("   3. Start the server: python main.py or ./start.sh")
    print("   4. Test the /health endpoint to verify AI provider")
    print("   5. Test the /api/chat endpoint with a sample prompt\n")


if __name__ == "__main__":
    asyncio.run(main())

