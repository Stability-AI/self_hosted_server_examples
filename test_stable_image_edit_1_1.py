import base64
import json
import math
import requests
from PIL import Image

from os import getenv

SSC_HOSTING_PORT = getenv("SSC_HOSTING_PORT", "8080")

# Set up the request details
url = f"http://localhost:{SSC_HOSTING_PORT}/invocations"

init_image = "assets/dapper_cat.jpg"
mask_image = "assets/mask.jpg"
style_image = "assets/chicken.png"


b64_encoded_image = base64.b64encode(open(init_image, "rb").read()).decode("utf-8")
b64_encoded_mask = base64.b64encode(open(mask_image, "rb").read()).decode("utf-8")
b64_encoded_style = base64.b64encode(open(style_image, "rb").read()).decode("utf-8")




workflows = [
    'outpaint',
    "style-transfer"
]

workflow_request_dict = {
    'outpaint': {
        "image":  b64_encoded_image,
        "prompt": "magical volcanoes of precious stones",
        "output_format": "png",
        "left": 2000,
        "right": 2000,
        "up": 2000,
        "down": 2000,
        "seed": 123
        },
    'style-transfer': {
        "prompt": "a very handsome cat",
        "init_image": b64_encoded_image,
        "style_image": b64_encoded_style,
        "style_strength": 0.9,
        "output_format": "png",
        "composition_fidelity": 0.9,
        "output_format": "png",
        # "change_strength": 0.1,
        # "seed": 123
    }
}

workflow_request_tuples = [(workflow, workflow_request_dict[workflow]) 
                          for workflow in workflows 
                          if workflow in workflow_request_dict]

for workflow, request_dict in workflow_request_tuples:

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
    if response.status_code == 200:
        # Parse the JSON response
        response_json = response.json()
        # Extract the first element from the "images" list
        image_base64 = response_json['body']['images'][0]
        
        if image_base64:
            image_data = base64.b64decode(image_base64)
            
            # Save the decoded image as a JPEG file
            fname = f"output_{workflow}.jpeg"
            with open(fname, "wb") as image_file:
                image_file.write(image_data)
            
            print(f"Image saved as {fname}")
        else:
            print("No image data found in the response.")
    else:
        
        print(f"Request failed with status code {response.status_code}: {response.text}")
