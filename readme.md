## AI Video Liveness Detection

In the digital era, identity verification (**KYC**) must be secure against fraud attempts. This **Video Face Liveness Detection** project serves as a solution to ensure that the verified identity belongs to a **real person (LIVE)**, and not a *spoofing* attempt like a photo or a mask.

Let's trace the system's journey, from its data foundation to the final detection results presented to the user.

## Table of Contents
1.  Dataset Selection
2.  AI Model Selection
3.  System Design: Backend Architecture
4.  Proving Accuracy: API Testing
5.  Final Experience: Frontend Display
6.  How to Run Backend
7.  How to Run Frontend


### 1. Dataset Selection

Everything starts with data. To create a smart and robust model, we choose relevant and challenging data sources. We utilize a combination of open-source datasets to obtain selfie video data:

**a. asian-people-liveness-detection-video-dataset** (Hugging Face) $\rightarrow$ [https://huggingface.co/datasets/UniqueData/asian-people-liveness-detection-video-dataset](https://huggingface.co/datasets/UniqueData/asian-people-liveness-detection-video-dataset)

![ss](./ss/data-set-video-selfie.jpg)

**b. On-Device Face Liveness Detection** (Kaggle) $\rightarrow$ [https://www.kaggle.com/datasets/trainingdatapro/on-device-face-liveness-detection](https://www.kaggle.com/datasets/trainingdatapro/on-device-face-liveness-detection)

![ss](./ss/data-set-video-selfie-2.jpg)

The **diversity of this data** ensures that the model not only recognizes a face but can also differentiate authentic movement and texture patterns.

***

### 2. AI Model Selection

The intelligence foundation of this system relies on the model used in this research: **Molkaatb Liveness\_Vit**, which is hosted on the **Hugging Face** platform. $\rightarrow$ [https://huggingface.co/Molkaatb/Liveness_Vit/tree/main](https://huggingface.co/Molkaatb/Liveness_Vit/tree/main)

![ss](./ss/model-ai.jpg)

***

### 3. System Design: Backend Architecture

Once the data and model were ready, we designed an efficient system architecture.

As seen in the diagram below, the *flow* starts from the **Frontend** (either PWA or other applications) which records and sends the *selfie video* to the **BackendServer** with duration around **10 second (make size will be small around 2MB to 5MB)**

The received video is temporarily stored, and the analysis process is then handed over to the **Model AI - Liveness Detection**.

![ss](./design/architecture.jpg)


The API (`/api/v1/liveness-check`) acts as the bridge. Its primary task is to receive the video, call the **liveness\_engine.py** module containing the AI model's logic, and return the verification result as quickly as possible.

***

### 4. Proving Accuracy: API Testing

The system is verified through direct API testing using **Postman**. We need to ensure that the *backend* provides consistent and informative responses for both successful and failed scenarios.

**Scenario 1: LIVE (Successful Verification)**
When an authentic video (live person) is uploaded, the API responds with the status `"is_live": true` and a high confidence level (e.g., **confidence\_score: 0.683**). A clear *status message* confirms the success.

![ss](./ss/postmant-liveness-true.jpg)

**Scenario 2: SPOOF (Failed Verification)**
Conversely, when we test with a fraudulent video (*spoof* attack), the system immediately responds with the status `"is_live": false`. The model returns a lower *confidence score* (e.g., **0.493**) regarding the authenticity, effectively rejecting the fraud attempt.

![ss](./ss/postmant-liveness-false.jpg)

***

### 5. Final Experience: Frontend Display

The result of the complex *backend* process must be translated into a simple and instant experience for the user.

On the *frontend* display, after the recording is complete and the analysis is done, the result is immediately shown:

* **LIVE! (Success)**: If the system is confident it's a real person, the user sees a green checkmark with the verification score, informing them that the identity verification was successful.

![ss](./ss/frontent-1-live.jpg)

* **SPOOF! (Failure)**: If the system detects a *spoofing* attempt, the user will see a red cross. This indicates that the system has protected against potential fraud and prompts the user to repeat the verification correctly.

![ss](./ss/frontent-1-false.jpg)


### 6. How to Run Backend

For run backend 

a. type command Open folder backend
``` 
cd backend
 ```

b. download model AI molkaatv https://huggingface.co/Molkaatb/Liveness_Vit/tree/main

```
   cd molkaatb
   wget https://huggingface.co/Molkaatb/Liveness_Vit/blob/main/model.safetensors
```
c. install depedency lib

```
pip3 requirment.txt
```

d. run program backend 

```
  python3 app.py
```

![ss](./ss/run-backend.png)

### 7. How to Run Frontend

for run frontnend copy-paste folder frontend to dokucumt root / htdocs your webserver server (ex: nginx, apache)

![ss](./ss/frontend.png)





