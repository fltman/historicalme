from openai import OpenAI
import base64
import os
import json
import sys

from dotenv import load_dotenv
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# Function to encode the image
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def generate_historical_prompts(base64_image):
    """Generate historical prompts using Claude Sonnet"""
    
    prompt_generator_text = """Generate a JSON array containing 10 creative prompts for placing the person from the provided reference photo into surprising and diverse historical events. Each prompt should be photorealistic and historically accurate. Return ONLY valid JSON in this exact format:
{
  "historical_prompts": [
    {
      "event": "Event Name",
      "year": "YYYY",
      "prompt": "Full detailed prompt for image generation"
    }
  ]
}

Requirements for each prompt:
- Include specific historical details (clothing, setting, atmosphere)
- Mention authentic period photography style
- Specify how the reference person should be integrated
- Cover diverse time periods and types of events (discoveries, celebrations, expeditions, cultural moments, scientific achievements, etc.)
- Mix famous and lesser-known but visually interesting historical moments
- Ensure variety in geography and culture
- Include appropriate period dress and context
- the person should be in the foreground of the image
- Each prompt should be 3-4 sentences with rich visual details
- the prompts should put the person clearly in the foreground of the image
- the prompt should start with 'Generate a photorealistic extreme close up image of the person from the provided reference photo placed into '

example: 'Generate a photorealistic extreme close-up portrait of the person from the provided reference photo placed into the Apollo 11 moon landing scene from July 20, 1969. The person should be facing directly toward the camera, filling most of the frame from shoulders up, wearing an authentic NASA A7L spacesuit with helmet. Preserve their exact facial features, gender presentation, and visible haircut/hairstyle from the reference photo - their face should be clearly visible through the helmet's clear inner visor, with the golden reflective outer visor coating creating a slight tint. Their natural hair should be visible inside the helmet. In the golden visor's reflection, show the lunar module Eagle and the photographer. Include accurate details: the helmet's white shell, communication cap visible but not hiding their hair, oxygen tubes, and the American flag patch on the spacesuit shoulder. In the slightly blurred background, show stark black space and grey lunar surface. Style should match original NASA photography - slightly grainy 1969 Hasselblad camera quality, with harsh unfiltered sunlight creating dramatic shadows.'
example: 'Generate a photorealistic extreme close-up portrait of the person from the provided reference photo placed into the historic fall of the Berlin Wall scene from November 9, 1989. The person should be facing directly toward the camera, filling most of the frame from shoulders up, maintaining their exact facial features, gender presentation, and hairstyle from the reference photo. They should be wearing period-appropriate late 1980s clothing - denim jacket collar visible, possibly a scarf, but their original haircut/hairstyle should remain unchanged and clearly visible. Their face should show pure joy and emotion - perhaps tears of happiness, laughing, or shouting in celebration, while preserving their distinct facial characteristics. Champagne spray or concrete dust might be visible on their face. In the slightly blurred background, include the celebratory chaos: graffiti-covered Berlin Wall, silhouettes of people with hammers, camera flashes, and Brandenburg Gate lights. Style should match 1989 news photography - slightly grainy photojournalistic quality, with dramatic lighting across their recognizable features.'
example: 'Generate a photorealistic extreme close-up portrait of the person from the provided reference photo placed into the competitive fossil hunting of the Bone Wars in the American West during summer 1877. The person should be facing directly toward the camera, filling most of the frame from shoulders up, preserving their exact facial features, gender presentation, and natural haircut/hairstyle from the reference photo. They should be wearing authentic 1870s frontier expedition clothing - canvas work shirt collar visible, leather vest, wide-brimmed hat that doesn't completely hide their hair. Their recognizable facial features should show dust and dirt from excavation work, with their expression showing intense focus or excitement while maintaining their distinct characteristics. Their original hairstyle should be visible beneath or around the hat. In the slightly blurred background, include hints of Wyoming or Colorado badlands and partially exposed fossils. Style should match 1870s expedition photography - sepia-toned with harsh frontier sunlight creating dramatic shadows across their preserved facial features.'
Surprise me with creative and unexpected historical moments - not just the most obvious ones. Think beyond just political events - include scientific discoveries, cultural phenomena, exploration, sports, entertainment, technological breakthroughs, etc."""

    response = client.chat.completions.create(
        model="anthropic/claude-sonnet-4",
        messages=[
            {
                "role": "user",
                "temperature": 0.5,
                "content": [
                    {
                        "type": "text",
                        "text": prompt_generator_text
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
    )
    
    if response.choices and response.choices[0].message.content:
        return response.choices[0].message.content
    return None

def generate_image_from_prompt(prompt, filename):
    """Generate an image using Gemini based on the prompt"""
    
    response = client.chat.completions.create(
        model="google/gemini-2.5-flash-image-preview:free",
        messages=[
            {
                "role": "user",
                "content": f"Generate an image: {prompt}"
            }
        ],
    )
    
    # Extract and save the image from the response
    if response.choices and response.choices[0].message:
        message = response.choices[0].message
        
        # Print any textual content
        if message.content:
            print(f"Text response for {filename}:", message.content)
        
        # Check if there are images in the message
        if hasattr(message, 'images') and message.images:
            for image_data in message.images:
                if image_data["type"] == "image_url" and image_data["image_url"]["url"].startswith("data:image"):
                    # Extract base64 data from data URL
                    data_url = image_data["image_url"]["url"]
                    # Format: data:image/png;base64,<base64_data>
                    base64_data = data_url.split(',', 1)[1]
                    
                    # Decode and save the image
                    with open(filename, "wb") as f:
                        f.write(base64.b64decode(base64_data))
                    print(f"Image saved as {filename}")
                    return True
        else:
            print(f"No images found in response for {filename}")
    return False

def main():
    if len(sys.argv) != 2:
        print("Usage: python historical_image_generator.py <image_path>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # Check if image file exists
    if not os.path.exists(image_path):
        print(f"Error: Image file '{image_path}' not found")
        sys.exit(1)
    
    print("Encoding input image...")
    base64_image = encode_image(image_path)
    
    print("Generating historical prompts using Claude Sonnet...")
    prompts_json = generate_historical_prompts(base64_image)
    
    if not prompts_json:
        print("Failed to generate prompts")
        sys.exit(1)
    
    print("Generated prompts:")
    print(prompts_json)
    
    try:
        # Clean the JSON response (remove markdown code blocks if present)
        clean_json = prompts_json.strip()
        if clean_json.startswith('```json'):
            # Remove ```json from the beginning and ``` from the end
            clean_json = clean_json[7:]  # Remove ```json
            if clean_json.endswith('```'):
                clean_json = clean_json[:-3]  # Remove ```
        elif clean_json.startswith('```'):
            # Remove ``` from beginning and end
            clean_json = clean_json[3:]
            if clean_json.endswith('```'):
                clean_json = clean_json[:-3]
        
        clean_json = clean_json.strip()
        
        # Parse the JSON response
        prompts_data = json.loads(clean_json)
        historical_prompts = prompts_data["historical_prompts"]
        
        # Save the prompts to a file
        with open("historical_prompts.json", "w") as f:
            json.dump(prompts_data, f, indent=2)
        print("Prompts saved to historical_prompts.json")
        
        # Generate images for each prompt
        print(f"\nGenerating {len(historical_prompts)} historical images...")
        
        for i, prompt_info in enumerate(historical_prompts, 1):
            event = prompt_info["event"]
            year = prompt_info["year"]
            prompt = prompt_info["prompt"]
            
            filename = f"historical_{i:02d}_{event.replace(' ', '_').replace('/', '_')[:30]}_{year}.png"
            
            print(f"\n--- Generating image {i}/{len(historical_prompts)} ---")
            print(f"Event: {event} ({year})")
            print(f"Prompt: {prompt[:100]}...")
            
            success = generate_image_from_prompt(prompt, filename)
            if success:
                print(f"✓ Successfully generated {filename}")
            else:
                print(f"✗ Failed to generate {filename}")
        
        print("\n🎉 Historical image generation complete!")
        
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        print("Raw response:")
        print(prompts_json)
    except KeyError as e:
        print(f"Error: Missing key in JSON response: {e}")
        print("Raw response:")
        print(prompts_json)

if __name__ == "__main__":
    main()
