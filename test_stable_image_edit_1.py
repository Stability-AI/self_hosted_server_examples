import base64
import json

import requests
from PIL import Image, ImageOps

from os import getenv

SSC_HOSTING_PORT = getenv("SSC_HOSTING_PORT", "8080")

# Set up the request details
url = f"http://localhost:{SSC_HOSTING_PORT}/invocations"


init_image = "assets/dapper_cat.jpg"
mask_image = "assets/mask.jpg"

b64_encoded_image = base64.b64encode(open(init_image, "rb").read()).decode("utf-8")
b64_encoded_mask = base64.b64encode(open(mask_image, "rb").read()).decode("utf-8")

mask = Image.open(mask_image)
inverted_mask = ImageOps.invert(mask.convert('RGB'))
inverted_mask.save("assets/mask_inverted.jpg")

b64_encoded_inverted_mask = base64.b64encode(open("assets/mask_inverted.jpg", "rb").read()).decode("utf-8")

workflows = [
    'erase-object',
    'remove-bg',
    'control-structure',
    'control-sketch',
    'style-guide',
    'search-replace',
    'inpaint',
    'recolor'
]

workflow_request_dict = {
    'erase-object': {
            "image":  b64_encoded_image,
            "seed": 123,
            "mask": b64_encoded_mask,
            "grow_mask": 3,
            "output_format": "png",
        },
    'remove-bg': {
            "image":  b64_encoded_image,
            "output_format": "png",
        },
    'control-structure': {
            "image": b64_encoded_image,
            "prompt": f"a cottage made of wood",
            "control_strength": 0.75,
            "seed": 123,
            "output_format": "png",
        },
    'control-sketch': {
            "image": b64_encoded_image,
            "prompt": "a leaopard",
            "negative_prompt": "a cat",
            "control_strength": 0.75,
            "seed": 123,
            "output_format": "png",
            "style_preset": "line-art"
        },
    'style-guide': {
            "image": b64_encoded_image,
            "prompt": "a vintage teapot and tea set",
            "negative_prompt": "modern",
            "aspect_ratio": "2:3",
            "fidelity": 0.2,
            "seed": 123,
            "output_format": "png",
            "style_preset": "analog-film"
        },
    'search-replace': {
            "image": b64_encoded_image,
            "prompt": "sheriff's badge",
            "search_prompt": "gold brooch",
            "seed": 0,
            "output_format": "png",
        },
    'inpaint': {
            "image": b64_encoded_image,
            "prompt": "a man",
            "seed": 123,
            "mask": b64_encoded_inverted_mask,
            "grow_mask": 100,
            "output_format": "png",
        },
    'recolor': {
            "image": b64_encoded_image,
            "prompt": "solid green",
            "negative_prompt": "black and white",
            "select_prompt": "jacket",
            "seed": 123,
            "grow_mask": 8,
            "output_format": "png",
            "style_preset": "modeling-compound"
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
        "x-amzn-sagemaker-custom-attributes": encoded_attributes,  
    }

    # Send the request
    print(f"Sending request for workflow: {workflow}")
    response = requests.post(url, headers=headers, data=json.dumps(request_dict))
    print(f"\t\t{workflow} Response status code: {response.status_code}\n")
    # Check if the response is successful
    if response.status_code == 200:
        # Parse the JSON response
        response_json = response.json()
        try:
            print(f"metering string is: {response_json['metering']}")
            image_base64 = response_json['body']['images'][0]
        except:
            image_base64 = response_json['images'][0] 


        if image_base64:
            # Decode the base64 image data
            image_data = base64.b64decode(image_base64)
            
            # Save the decoded image filetype specified in output_format
            fname = f"output_{workflow}.jpeg"
            with open(fname, "wb") as image_file:
                image_file.write(image_data)
            
            print(f"Image saved as {fname}")
        else:
            print("No image data found in the response.")

    else:
        
        print(f"Request failed with status code {response.status_code}: {response.text}")
