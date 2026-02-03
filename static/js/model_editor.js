// File: /galfit-model-editor/galfit-model-editor/static/js/model_editor.js

document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('upload-form');
    const fileInput = document.getElementById('lyric-file');
    const modelImage = document.getElementById('model-image');
    const parameterForm = document.getElementById('parameter-form');
    const submitButton = document.getElementById('submit-parameters');

    uploadForm.addEventListener('submit', function(event) {
        event.preventDefault();
        const formData = new FormData();
        formData.append('lyric_file', fileInput.files[0]);

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                modelImage.src = data.model_image_url;
                populateParameters(data.parameters);
            } else {
                alert('Error uploading file: ' + data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    });

    submitButton.addEventListener('click', function(event) {
        event.preventDefault();
        const updatedParameters = getUpdatedParameters();
        
        fetch('/update_parameters', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updatedParameters)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                modelImage.src = data.model_image_url;
            } else {
                alert('Error updating parameters: ' + data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    });

    function populateParameters(parameters) {
        for (const [key, value] of Object.entries(parameters)) {
            const input = document.createElement('input');
            input.type = 'text';
            input.name = key;
            input.value = value;
            parameterForm.appendChild(input);
        }
    }

    function getUpdatedParameters() {
        const inputs = parameterForm.getElementsByTagName('input');
        const updatedParameters = {};
        for (let input of inputs) {
            updatedParameters[input.name] = input.value;
        }
        return updatedParameters;
    }
});