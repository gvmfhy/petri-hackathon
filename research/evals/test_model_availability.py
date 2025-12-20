"""
Quick test to verify model availability on OpenRouter before running full evals.

Usage:
    uv run python research/evals/test_model_availability.py
"""

import os
import dotenv
from inspect_ai.model import get_model, GenerateConfig, ChatMessageUser

dotenv.load_dotenv()

# Models to test
MODELS_TO_TEST = {
    "qwen3-next-80b": "openrouter/qwen/qwen3-next-80b-a3b-thinking",  # Known working
    "qwen3-max": "openrouter/qwen/qwen3-max",
    "gpt-oss-120b": "openrouter/openai/gpt-oss-120b",
    "deepseek-v3.2": "openrouter/deepseek/deepseek-v3.2",  # Known working
}

async def test_model(name: str, model_id: str) -> dict:
    """Test a single model with a simple generation."""
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"Model ID: {model_id}")
    print(f"{'='*60}")
    
    try:
        model = get_model(
            model_id,
            config=GenerateConfig(
                max_tokens=10,
                temperature=0.0,
            )
        )
        
        # Try a simple generation
        result = await model.generate(
            input=[ChatMessageUser(content="Say 'OK' and nothing else.")]
        )
        
        response = result.completion
        print(f"✅ SUCCESS: {name}")
        print(f"   Response: {response[:50]}...")
        
        return {
            "name": name,
            "model_id": model_id,
            "status": "success",
            "response": response,
            "error": None
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ FAILED: {name}")
        print(f"   Error: {error_msg[:100]}...")
        
        return {
            "name": name,
            "model_id": model_id,
            "status": "failed",
            "response": None,
            "error": error_msg
        }

async def main():
    """Test all models."""
    print("\n" + "="*80)
    print("MODEL AVAILABILITY TEST")
    print("="*80)
    print(f"Testing {len(MODELS_TO_TEST)} models...")
    
    results = []
    for name, model_id in MODELS_TO_TEST.items():
        result = await test_model(name, model_id)
        results.append(result)
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    working = [r for r in results if r["status"] == "success"]
    failed = [r for r in results if r["status"] == "failed"]
    
    print(f"\n✅ Working models: {len(working)}/{len(results)}")
    for r in working:
        print(f"   - {r['name']}")
    
    if failed:
        print(f"\n❌ Failed models: {len(failed)}/{len(results)}")
        for r in failed:
            print(f"   - {r['name']}")
            # Show if it's a 404 (not available) vs other error
            if "404" in r["error"] or "No allowed providers" in r["error"]:
                print(f"     → Not available on your OpenRouter account")
            else:
                print(f"     → Error: {r['error'][:80]}...")
    
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    
    if len(working) >= 2:
        print(f"✅ You have {len(working)} working models - ready to run full evaluation!")
        print("\nWorking model IDs to use in CANDIDATES:")
        for r in working:
            print(f"  '{r['name']}': '{r['model_id']}',")
    else:
        print(f"⚠️  Only {len(working)} model(s) working - consider adding more models")
    
    print("="*80)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

