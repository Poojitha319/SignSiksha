# SignSiksha

A prototype mobile app for teaching deaf students through sign language, with
lesson videos, alphabet practice and a camera tool that reads a hand sign.

The goal is maths and science lessons in Indian Sign Language for students in
Gujarat. This repository is a working prototype of that idea, not a released
product. The sections below say exactly what works today.

## What works

| Feature | How |
|---|---|
| Sign-up and login | Firebase Authentication, with a separate admin login |
| Lesson videos | A teacher uploads a video; students browse and play it |
| Alphabet practice | Each letter opens its sign video |
| Sign to letter | Take a photo of a hand sign; the server replies with the letter and how sure it is |
| Maths screen | Basic exercises |

## What is not built yet

- **Text to sign and speech to sign.** The buttons are on the Conversion Tools
  screen but do nothing yet.
- **Indian Sign Language recognition.** The sign-to-letter model was trained on
  the Sign Language MNIST dataset, which is American fingerspelling: 24 letters,
  with J and Z left out because they need movement. It reads a single photo, not
  live video.
- **Progress tracking and parent or teacher roles.** The database tables exist;
  the screens do not.
- **Two more models** in `sign/signlang/models/` (`action.h5`, `sign.hdf5`) are
  trained for word-level signs from video and are not connected to the API.

## How it fits together

    Flutter app  ──HTTP──>  Django REST API  ──>  SQLite, media files
                                   │
                                   └──>  Keras model (sign to letter)

- `lib/` is the Flutter app.
- `sign/` is the Django project. `sign/signlang/recognise.py` prepares the photo
  and runs the model; `views.py` holds the API.

## API

| Method | Path | Does |
|---|---|---|
| POST | `/api/predict/` | Reads the hand sign in a photo |
| POST | `/media/upload-video/` | Uploads a lesson video |
| GET | `/media/videos/` | Lists lesson videos |
| GET | `/media/videos/<id>/` | One lesson video |
| GET | `/api/alphabet/<letter>/`, `/api/number/<n>/`, `/api/word/<word>/` | Sign for a letter, number or word |
| GET | `/api/maths/`, `/api/science/` | Exercises and lessons |
| GET | `/api/progress/<student_id>/` | A student's progress |

Reading a sign:

    curl -F image=@hand.jpg http://127.0.0.1:3000/api/predict/

    {
      "letter": "K",
      "confidence": 0.91,
      "alternatives": [
        {"letter": "V", "confidence": 0.05},
        {"letter": "R", "confidence": 0.02}
      ]
    }

The photo is sent as a file field named `image`, up to 5 MB. The server turns
it grey, crops it square and shrinks it to 28 by 28 pixels, which is what the
model was trained on. A plain background and one hand filling the frame give
the best result.

| Status | Meaning |
|---|---|
| 400 | No image, or the file is not a readable image |
| 413 | Image larger than 5 MB |
| 503 | The model or TensorFlow is missing on the server |

## Run it

**API**

    cd sign
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver 0.0.0.0:3000

The app expects the API on port 3000.

**App**

    flutter pub get
    flutter run

You need your own Firebase project and its config file. On a real phone, change
the server address in `lib/services/` to your computer's address on the network.

## Tests

    cd sign
    python manage.py test

The tests cover the photo preparation, the predict endpoint and the video API.
They use a stand-in model, so they run without TensorFlow.

## Stack

| Part | Built with |
|---|---|
| App | Flutter, Firebase Authentication |
| API | Django, Django REST Framework, SQLite |
| Model | TensorFlow / Keras, Pillow |
