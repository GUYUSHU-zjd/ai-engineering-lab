// app/static/js/models.js
// 模型可视化页面的JavaScript代码

// API基础URL
const API_BASE_URL = '/api/v1';

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeModelPage();
    loadModelInfo();
});

// 初始化模型页面
function initializeModelPage() {
    console.log('初始化模型可视化页面');
    
    // 绑定文件上传事件
    const uploadInput = document.getElementById('imageUpload');
    const dropZone = document.getElementById('dropZone');
    
    if (uploadInput) {
        uploadInput.addEventListener('change', handleImageUpload);
    }
    
    if (dropZone) {
        dropZone.addEventListener('dragover', handleDragOver);
        dropZone.addEventListener('drop', handleDrop);
    }
    
    // 绑定示例图像点击事件
    const sampleImages = document.querySelectorAll('.sample-image');
    sampleImages.forEach(img => {
        img.addEventListener('click', () => {
            runSamplePrediction(img.dataset.sample);
        });
    });
}

// 加载模型信息
async function loadModelInfo() {
    try {
        showLoading('model-info', true);
        
        const response = await fetch(`${API_BASE_URL}/digit-recognition/info`);
        const data = await response.json();
        
        if (response.ok) {
            displayModelInfo(data);
        } else {
            throw new Error(data.detail || '获取模型信息失败');
        }
    } catch (error) {
        console.error('加载模型信息失败:', error);
        displayModelError('加载模型信息失败: ' + error.message);
    } finally {
        showLoading('model-info', false);
    }
}

// 显示模型信息
function displayModelInfo(modelInfo) {
    const modelInfoDiv = document.getElementById('modelInfo');
    if (!modelInfoDiv) return;
    
    // 更新模型状态显示
    const statusElement = document.getElementById('modelStatus');
    if (statusElement) {
        if (modelInfo.model_file_exists && modelInfo.model_loaded) {
            statusElement.innerHTML = '<span class="status-indicator status-success"></span> 模型已就绪';
            statusElement.className = 'model-status status-ready';
        } else if (modelInfo.model_file_exists) {
            statusElement.innerHTML = '<span class="status-indicator status-warning"></span> 模型文件存在但未加载';
            statusElement.className = 'model-status status-loading';
        } else {
            statusElement.innerHTML = '<span class="status-indicator status-error"></span> 模型文件不存在';
            statusElement.className = 'model-status status-error';
        }
    }
    
    // 填充模型详细信息
    const infoFields = {
        'modelName': modelInfo.model_name,
        'modelDescription': modelInfo.description,
        'inputShape': modelInfo.input_shape,
        'outputClasses': modelInfo.output_classes
    };
    
    Object.keys(infoFields).forEach(key => {
        const element = document.getElementById(key);
        if (element) {
            element.textContent = infoFields[key];
        }
    });
    
    // 显示模型信息区域
    modelInfoDiv.style.display = 'block';
    
    // 如果模型未就绪，显示提示信息
    if (!modelInfo.model_loaded) {
        const predictionSection = document.getElementById('predictionSection');
        if (predictionSection) {
            predictionSection.style.display = 'none';
        }
        
        const modelWarning = document.getElementById('modelWarning');
        if (modelWarning) {
            modelWarning.style.display = 'block';
            const warningMessage = document.getElementById('warningMessage');
            if (warningMessage) {
                warningMessage.innerHTML = `
                    <p><strong>模型未就绪:</strong></p>
                    <p>模型文件路径: ${modelInfo.model_file_path}</p>
                    <p>请确保模型文件已放置在正确位置，然后刷新页面。</p>
                `;
            }
        }
    } else {
        // 模型就绪，显示预测区域
        const predictionSection = document.getElementById('predictionSection');
        if (predictionSection) {
            predictionSection.style.display = 'block';
        }
        
        const modelWarning = document.getElementById('modelWarning');
        if (modelWarning) {
            modelWarning.style.display = 'none';
        }
    }
}

// 显示模型错误信息
function displayModelError(message) {
    const modelInfoDiv = document.getElementById('modelInfo');
    if (modelInfoDiv) {
        modelInfoDiv.innerHTML = `
            <div class="error-message">
                <h3>❌ 模型信息加载失败</h3>
                <p>${message}</p>
                <button onclick="loadModelInfo()" class="retry-button">重试</button>
            </div>
        `;
        modelInfoDiv.style.display = 'block';
    }
}

// 处理拖拽事件
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropZone = document.getElementById('dropZone');
    if (dropZone) {
        dropZone.classList.add('drag-over');
    }
}

// 处理文件拖放
function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropZone = document.getElementById('dropZone');
    if (dropZone) {
        dropZone.classList.remove('drag-over');
    }
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleImageFile(files[0]);
    }
}

// 处理图像上传
function handleImageUpload(e) {
    const file = e.target.files[0];
    if (file) {
        handleImageFile(file);
    }
}

// 处理图像文件
function handleImageFile(file) {
    // 检查文件类型
    if (!file.type.match('image.*')) {
        alert('请选择图像文件 (JPEG/PNG)');
        return;
    }
    
    // 显示预览
    const reader = new FileReader();
    reader.onload = function(e) {
        const previewImage = document.getElementById('previewImage');
        if (previewImage) {
            previewImage.src = e.target.result;
            previewImage.style.display = 'block';
        }
        
        // 隐藏之前的结果
        hidePredictionResults();
    };
    reader.readAsDataURL(file);
    
    // 执行预测
    runPrediction(file);
}

// 运行预测
async function runPrediction(file) {
    try {
        showLoading('prediction', true);
        
        const formData = new FormData();
        formData.append('image', file);
        
        const response = await fetch(`${API_BASE_URL}/digit-recognition/predict`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            displayPredictionResults(data.result);
        } else {
            throw new Error(data.detail || '预测失败');
        }
    } catch (error) {
        console.error('预测失败:', error);
        displayPredictionError(error.message);
    } finally {
        showLoading('prediction', false);
    }
}

// 运行示例预测
async function runSamplePrediction(sampleName) {
    try {
        showLoading('prediction', true);
        
        // 这里应该调用后端API来获取示例图像并进行预测
        // 由于这是一个演示，我们模拟预测结果
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        // 模拟结果
        const mockResults = {
            'sample1': {
                predicted_digit: 7,
                confidence: 0.95,
                probabilities: [0.01, 0.02, 0.01, 0.01, 0.01, 0.01, 0.01, 0.95, 0.01, 0.01]
            },
            'sample2': {
                predicted_digit: 3,
                confidence: 0.87,
                probabilities: [0.01, 0.01, 0.01, 0.87, 0.02, 0.01, 0.02, 0.01, 0.03, 0.01]
            },
            'sample3': {
                predicted_digit: 9,
                confidence: 0.92,
                probabilities: [0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.92]
            }
        };
        
        const result = mockResults[sampleName];
        if (result) {
            displayPredictionResults(result);
        } else {
            throw new Error('未知示例');
        }
    } catch (error) {
        console.error('示例预测失败:', error);
        displayPredictionError(error.message);
    } finally {
        showLoading('prediction', false);
    }
}

// 显示预测结果
function displayPredictionResults(result) {
    // 显示主要结果
    const resultDisplay = document.getElementById('resultDisplay');
    if (resultDisplay) {
        resultDisplay.textContent = result.predicted_digit;
        resultDisplay.style.display = 'block';
    }
    
    // 显示置信度
    const confidenceValue = document.getElementById('confidenceValue');
    const confidenceBar = document.getElementById('confidenceBar');
    if (confidenceValue && confidenceBar) {
        confidenceValue.textContent = (result.confidence * 100).toFixed(2) + '%';
        confidenceBar.style.width = (result.confidence * 100) + '%';
    }
    
    // 显示概率分布
    const probabilitiesList = document.getElementById('probabilitiesList');
    if (probabilitiesList) {
        probabilitiesList.innerHTML = '';
        result.probabilities.forEach((prob, index) => {
            const li = document.createElement('li');
            li.innerHTML = `
                <span class="digit-label">${index}</span>
                <div class="probability-bar">
                    <div class="probability-fill" style="width: ${prob * 100}%"></div>
                </div>
                <span class="probability-value">${(prob * 100).toFixed(2)}%</span>
            `;
            probabilitiesList.appendChild(li);
        });
    }
    
    // 显示结果区域
    const resultSection = document.getElementById('resultSection');
    if (resultSection) {
        resultSection.style.display = 'block';
    }
}

// 显示预测错误
function displayPredictionError(message) {
    const resultSection = document.getElementById('resultSection');
    if (resultSection) {
        resultSection.innerHTML = `
            <div class="error-message">
                <h3>❌ 预测失败</h3>
                <p>${message}</p>
                <button onclick="loadModelInfo()" class="retry-button">重新检查模型状态</button>
            </div>
        `;
        resultSection.style.display = 'block';
    }
}

// 隐藏预测结果
function hidePredictionResults() {
    const resultSection = document.getElementById('resultSection');
    if (resultSection) {
        resultSection.style.display = 'none';
    }
}

// 显示/隐藏加载状态
function showLoading(section, show) {
    let loaderElement;
    
    switch(section) {
        case 'model-info':
            loaderElement = document.getElementById('modelInfoLoader');
            break;
        case 'prediction':
            loaderElement = document.getElementById('predictionLoader');
            break;
    }
    
    if (loaderElement) {
        loaderElement.style.display = show ? 'block' : 'none';
    }
    
    // 禁用上传区域
    const dropZone = document.getElementById('dropZone');
    if (dropZone) {
        dropZone.style.pointerEvents = show ? 'none' : 'auto';
    }
}

// 重试加载模型信息
function retryLoadModelInfo() {
    loadModelInfo();
}