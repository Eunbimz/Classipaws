# Classipaws 🐾

Classipaws is a full-stack, containerized web application designed for high-accuracy classification of dog and cat breeds. The application combines a modern Next.js user interface, a high-performance Python FastAPI backend running a custom-trained **EfficientNetB0** model, a relational PostgreSQL database, and MinIO for local S3-compliant image storage.

> [!NOTE]
> This project is fully made with an AI agent for research purposes.

---

## 🚀 Key Features

*   **Custom Breed Classification**: Classifies 37 distinct pet breeds (12 cat breeds and 25 dog breeds) with high confidence.
*   **Robust Preprocessing Pipeline**: Automatically handles EXIF-orientation transpose (auto-rotates phone uploads), RGB channel conversion (rgba/greyscale protection), and bilinear scaling to align with the training dataset.
*   **Local S3 Storage (MinIO)**: Fully functional local replacement for AWS S3 for uploading and serving pet images.
*   **Relational Persistence**: Uses PostgreSQL to track prediction history and user metadata, complete with cascading deletion constraints and compound B-tree index optimizations for reverse-chronological retrieval.
*   **Modern Next.js Client**: Premium, responsive user experience for uploading photos, tracking prediction history, and user registration.
*   **Production-Ready Containerization**: Built using multi-stage Docker builds (Next.js standalone and lightweight Python-slim runners) coordinated via Docker Compose.

---

## 🛠️ Technology Stack

*   **Frontend**: Next.js (TypeScript, React, standalone server configuration)
*   **Backend**: FastAPI (Python 3.11, Uvicorn ASGI server)
*   **Deep Learning**: TensorFlow / Keras, EfficientNetB0
*   **Database**: PostgreSQL 15
*   **Object Storage**: MinIO (Local S3-compliant object store API)
*   **Orchestration**: Docker, Docker Compose

---

## 📂 Project Structure

```
Classipaws/
├── backend/                  # FastAPI Python Backend
│   ├── app/                  # Application code
│   │   ├── ml/               # Machine Learning inference modules (classifier.py)
│   │   ├── routers/          # API endpoint routes
│   │   ├── services/         # Boto3/MinIO S3 service wrapper
│   │   └── main.py           # FastAPI entrypoint & Lifespan handler
│   ├── Dockerfile            # Optimized Python backend runner
│   └── requirements.txt      # Python dependencies
├── db/                       # Relational Database Schema
│   └── init.sql              # Tables, indices, foreign keys, and constraints
├── model/                    # ML Model Artifacts & Training History
│   ├── modelv1.keras         # Trained Keras model
│   └── *.ipynb               # Training & hyperparameter tuning notebook
├── src/                      # Next.js Frontend Source
├── public/                   # Frontend static assets
├── Dockerfile                # Multi-stage Next.js frontend runner (Alpine-based)
├── docker-compose.yml        # Multi-container local orchestration configuration
├── prd.md                    # Product Requirements Document (PRD)
└── README.md                 # Project documentation (this file)
```

---

## 🩺 Deep Learning Model & Preprocessing

The model is built on top of the **EfficientNetB0** architecture with a custom classification head (Global Average Pooling, Dense-ReLU, Dropout, and Softmax dense layer outputting 37 classes). 

### Class Mapping (Case-Insensitive Alphabetical)
The model was trained on the Oxford IIIT Pet dataset with classes sorted case-insensitively (matching target indices `0-36`).
```python
CLASS_NAMES = [
    "Abyssinian", "american_bulldog", "american_pit_bull_terrier", "basset_hound", "beagle",
    "Bengal", "Birman", "Bombay", "boxer", "British_Shorthair",
    "chihuahua", "Egyptian_Mau", "english_cocker_spaniel", "english_setter", "german_shorthaired",
    "great_pyrenees", "havanese", "japanese_chin", "keeshond", "leonberger",
    "Maine_Coon", "miniature_pinscher", "newfoundland", "Persian", "pomeranian",
    "pug", "Ragdoll", "Russian_Blue", "saint_bernard", "samoyed",
    "scottish_terrier", "shiba_inu", "Siamese", "Sphynx", "staffordshire_bull_terrier",
    "wheaten_terrier", "yorkshire_terrier"
]
```

### Preprocessing Alignment
EfficientNet incorporates a scaling layer within the model structure. Passing pre-scaled `[0, 1]` inputs leads to double-scaling, degrading predictions to a single saturated class index. The image preprocessing pipeline is written to preserve the raw `[0, 255]` float range:
1.  **EXIF-transposition**: Corrects photo rotation markers.
2.  **RGB Conversion**: Strips alpha channel and converts greyscale images.
3.  **Bilinear Resize**: Resizes image to exactly `(224, 224)` matching training interpolation.
4.  **No Normalization**: Converted directly to float32 numpy array with `[0, 255]` values.

---

## 跑 Running the Project

### Method A: Docker Compose (Recommended)

1.  **Configure Environment**: Copy `.env.example` in the root directory to `.env` (and similarly inside the `/backend` directory).
    ```bash
    cp .env.example .env
    cp backend/.env.example backend/.env
    ```
2.  **Build & Run Containers**: Launch the entire multi-container stack:
    ```bash
    docker compose up -d --build
    ```
3.  **Access Services**:
    *   **Frontend Webapp**: [http://localhost:3000](http://localhost:3000)
    *   **FastAPI API Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
    *   **MinIO Console Dashboard**: [http://localhost:9001](http://localhost:9001) *(default user/pass: `minioadmin`/`minioadmin`)*

---

### Method B: Manual Development Setup (Local)

#### 1. Database (PostgreSQL)
Ensure you have a running PostgreSQL instance. Create a database named `classipaws` and run the script in [db/init.sql](file:///D:/Coding/Classipaws/db/init.sql) to build the schema.

#### 2. MinIO (S3 replacement)
Run a local MinIO server. Create a bucket named `classipaws-uploads` and configure the policy to allow read/write access.

#### 3. Backend (FastAPI)
Create a Python 3.11 virtual environment, activate it, and launch the API server:
```bash
cd backend
python -m venv venv
source venv/bin/activate       # On Linux/macOS
# OR
.\venv\Scripts\activate        # On Windows

pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 4. Frontend (Next.js)
Install Node.js dependencies and start the development server:
```bash
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 📜 License

This project is developed for educational and development purposes.