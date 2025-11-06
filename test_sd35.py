import base64
import json

import requests
from PIL import Image
from os import getenv

SSC_HOSTING_PORT = getenv("SSC_HOSTING_PORT", "8080")

# Set up the request details
url = f"http://localhost:{SSC_HOSTING_PORT}/invocations"

# define image assets
init_image = "assets/dapper_cat.jpg"
mask_image = "assets/mask.jpg"

b64_encoded_image = base64.b64encode(open(init_image, "rb").read()).decode("utf-8")
b64_encoded_mask = base64.b64encode(open(mask_image, "rb").read()).decode("utf-8")

workflows = [
    'sd3_5',
    'core',
    'ultra'
]

fashion_prompt = """
fashion editorial portrait of a woman with medium-brown skin and short coiled hair, wearing an asymmetrical black mesh top and metallic jewelry, seated with shoulders angled and one arm lifted, eyes locked on camera, bathed in intersecting beams of hard directional light through window slats, layered shadows and highlights sculpting her face and body, high-contrast chiaroscuro lighting, abstract and bold, shot on 85mm in studio”
"""

workflow_request_dict = {
    'sd3_5': {
            "image":  b64_encoded_image,
            "seed": 123,
            "mode": "image-to-image",
            "prompt": "a sleepy tomato",
            "negative_prompt": "cartoon, sketch, animation",
            "output_format": "jpeg",
        },
    'core': {
            "seed": 5,
            "prompt": "a photograph of an impressionist oil painting of firey light shining through a forest at sunset, visible brushstrokes, thick paint, vibrant colors",
            "output_format": "jpeg",
        },
    'ultra': {
            "seed": 1234,
            "mode": "text-to-image",
            "prompt": fashion_prompt,
            "output_format": "jpeg",
            "output_format": "png",
        }
}

workflow_request_tuples = [(workflow, workflow_request_dict[workflow]) 
                          for workflow in workflows 
                          if workflow in workflow_request_dict]

for workflow, request_dict in workflow_request_tuples:
    assert type(workflow) == str
    assert type(request_dict) == dict
    custom_attributes = {"model": workflow}
    json_attributes = json.dumps(custom_attributes)
    encoded_attributes = base64.b64encode(json_attributes.encode('utf-8')).decode('utf-8')


    headers = {
        "Content-Type": "application/json",
        "accept": "application/json",
        "x-amzn-sagemaker-custom-attributes": encoded_attributes  
    }

    # Send the request
    print(f"Sending request for workflow: {workflow}")
    response = requests.post(url, headers=headers, data=json.dumps(request_dict))
    print(f"\t\t{workflow} Response status code: {response.status_code}\n")
    # Check if the response is successful
    if response.status_code == 200:
        # Parse the JSON response

        response_json = response.json()
        # Extract the first element from the "images" list
        try:
            image_base64 = response_json['body']['images'][0]
        except:
            import pdb; pdb.set_trace()
        
        if image_base64:
            # Decode the base64 image data
            image_data = base64.b64decode(image_base64)
            
            # Save the decoded image as file in specified output format
            fname = f"output_{workflow}.jpeg"
            with open(fname, "wb") as image_file:
                image_file.write(image_data)
            
            print(f"Image saved as {fname}")
        else:
            print("No image data found in the response.")
    else:
        
        print(f"Request failed with status code {response.status_code}: {response.text}")
