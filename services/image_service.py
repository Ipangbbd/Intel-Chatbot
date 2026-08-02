"""Image Generation Service - Multi-provider support"""

import os
import requests
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

PROVIDERS = {
    "replicate": {
        "name": "Replicate (FLUX.1 Schnell)",
        "url": "https://api.replicate.com/v1/predictions",
        "env_key": "REPLICATE_API_KEY",
        "model": "black-forest-labs/flux-schnell"
    },
    "stability": {
        "name": "Stability AI",
        "url": "https://api.stability.ai/v2beta/stable-image/generate/ultra",
        "env_key": "STABILITY_API_KEY"
    },
    "gemini": {
        "name": "Google Gemini (Nano Banana 2)",
        # "url": ""
        "env_key": "GEMINI_API_KEY",
        "model": "gemini-3.1-flash-image"
    },
    "custom": {
        "name": "Custom API",
        "url": "",
        "model": "",
        "temperature": 0.7
    }
}

_current_provider = "replicate"
_api_key = None
_imagen_enabled = False
_custom_config = {}


def init_imagen_client(api_key=None, provider="replicate", custom_config=None):
    global _api_key, _imagen_enabled, _current_provider, _custom_config
    
    if provider == "custom":
        if not custom_config:
            return False
        _custom_config = custom_config
        _api_key = custom_config.get("api_key")
    else:
        if not api_key:
            api_key = os.getenv(PROVIDERS[provider]["env_key"])
        
        if not api_key:
            print(f"[WARN] {PROVIDERS[provider]['env_key']} tidak ditemukan di .env")
            return False
        
        _api_key = api_key
    
    _current_provider = provider
    _imagen_enabled = True
    print(f"[OK] {PROVIDERS[provider]['name']} image generation ready.")
    return True


def is_enabled():
    return _imagen_enabled


def set_enabled(enabled):
    global _imagen_enabled
    _imagen_enabled = enabled


def get_current_provider():
    return _current_provider


def set_provider(provider):
    global _current_provider
    if provider in PROVIDERS:
        _current_provider = provider
        return True
    return False


def generate_image(prompt):
    if not _api_key or not _imagen_enabled:
        return False, "Image generation belum diaktifkan atau API key tidak valid."
    
    if _current_provider == "stability":
        return _generate_stability(prompt)
    elif _current_provider == "replicate":
        return _generate_replicate(prompt)
    elif _current_provider == "gemini":
        return _generate_gemini(prompt)
    elif _current_provider == "custom":
        return _generate_custom(prompt)
    else:
        return False, "Provider tidak dikenali"


def _generate_stability(prompt):
    try:
        response = requests.post(
            PROVIDERS["stability"]["url"],
            headers={
                "authorization": f"Bearer {_api_key}",
                "accept": "image/*"
            },
            files={"none": ''},
            data={
                "prompt": prompt,
                "output_format": "png",
                "aspect_ratio": "1:1"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            return _save_image(response.content, prompt)
        else:
            error_data = response.json() if response.content else {"error": "Unknown error"}
            return False, f"Stability AI error: {error_data}"
        
    except Exception as e:
        return False, f"Error: {str(e)}"


def _generate_replicate(prompt):
    try:
        response = requests.post(
            PROVIDERS["replicate"]["url"],
            headers={
                "Authorization": f"Bearer {_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "version": "black-forest-labs/flux-schnell",
                "input": {
                    "prompt": prompt,
                    "num_inference_steps": 4,
                    "guidance_scale": 0.0,
                    "output_format": "png"
                }
            },
            timeout=10
        )
        
        if response.status_code != 201:
            return False, f"Replicate error: {response.json()}"
        
        prediction = response.json()
        prediction_id = prediction["id"]
        
        for _ in range(60):
            status_response = requests.get(
                f"{PROVIDERS['replicate']['url']}/{prediction_id}",
                headers={"Authorization": f"Bearer {_api_key}"}
            )
            
            status_data = status_response.json()
            
            if status_data["status"] == "succeeded":
                image_url = status_data["output"][0] if isinstance(status_data["output"], list) else status_data["output"]
                
                img_response = requests.get(image_url, timeout=30)
                if img_response.status_code == 200:
                    return _save_image(img_response.content, prompt)
                else:
                    return False, "Failed to download generated image"
            
            elif status_data["status"] == "failed":
                return False, f"Generation failed: {status_data.get('error', 'Unknown error')}"
            
            time.sleep(2)
        
        return False, "Generation timeout - took too long"
        
    except Exception as e:
        return False, f"Error: {str(e)}"


def _generate_gemini(prompt):
    try:
        from google import genai
        
        client = genai.Client(api_key=_api_key)
        
        response = client.models.generate_content(
            model=PROVIDERS["gemini"]["model"],
            contents=prompt
        )
        
        if not response.candidates:
            return False, "Tidak ada response dari Gemini"
        
        for part in response.candidates[0].content.parts:
            if hasattr(part, 'inline_data') and part.inline_data:
                image_data = part.inline_data.data
                return _save_image(image_data, prompt)
        
        text_response = response.text if hasattr(response, 'text') else ""
        return False, f"Gemini tidak generate image. Response: {text_response[:200]}"
        
    except Exception as e:
        error_msg = str(e)
        if "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
            return False, "Quota Gemini API habis. Coba provider lain atau tunggu reset."
        return False, f"Gemini error: {error_msg}"


def _generate_custom(prompt):
    try:
        url = _custom_config.get("url")
        model = _custom_config.get("model")
        temperature = _custom_config.get("temperature", 0.7)
        
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "prompt": prompt,
                "temperature": temperature
            },
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if "image" in data and isinstance(data["image"], bytes):
                return _save_image(data["image"], prompt)
            
            if "url" in data:
                img_response = requests.get(data["url"], timeout=30)
                if img_response.status_code == 200:
                    return _save_image(img_response.content, prompt)
            
            if "data" in data and isinstance(data["data"], list) and len(data["data"]) > 0:
                if "url" in data["data"][0]:
                    img_response = requests.get(data["data"][0]["url"], timeout=30)
                    if img_response.status_code == 200:
                        return _save_image(img_response.content, prompt)
            
            return False, f"Unexpected response format: {str(data)[:200]}"
        else:
            return False, f"Custom API error: {response.status_code} - {response.text[:200]}"
        
    except Exception as e:
        return False, f"Error: {str(e)}"


def _save_image(image_data, prompt):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"generated_{timestamp}.png"
    filepath = os.path.join("static", "generated", filename)
    
    os.makedirs(os.path.join("static", "generated"), exist_ok=True)
    
    with open(filepath, "wb") as f:
        f.write(image_data)
    
    return True, {
        "filename": filename,
        "url": f"/static/generated/{filename}",
        "prompt": prompt
    }
