# Galfit Model Editor

## Overview
The Galfit Model Editor is a web application designed to facilitate the review and modification of galaxy model parameters using Galfit configuration files. Users can upload their `.lyric` files, visualize model images, and interactively edit parameters to refine their models.

## Project Structure
The project is organized into the following directories and files:

```
galfit-model-editor
├── static
│   ├── css
│   │   └── style.css          # CSS styles for the web application
│   ├── js
│   │   └── model_editor.js     # JavaScript for frontend functionality
│   └── uploads                # Directory for temporary file uploads
├── templates
│   └── model_review.html      # HTML template for the model review page
├── backend
│   ├── __init__.py           # Marks the backend directory as a Python package
│   ├── galfit_processor.py    # Logic for processing .lyric files and generating model images
│   └── file_handler.py        # Handles file uploads and management
├── app.py                     # Main entry point of the application
├── requirements.txt           # Lists Python dependencies required for the project
└── README.md                  # Documentation for the project
```

## Installation
To set up the project, follow these steps:

1. Clone the repository:
   ```
   git clone <repository-url>
   cd galfit-model-editor
   ```

2. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage
1. Start the Flask application:
   ```
   python app.py
   ```

2. Open your web browser and navigate to `http://127.0.0.1:5000` to access the Galfit Model Editor.

3. Use the interface to upload a `.lyric` file, view the model image, and edit parameters as needed.

## Contributing
Contributions are welcome! Please fork the repository and submit a pull request with your changes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.