// 模型功能页面JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // 初始化页面
    initPage();
    
    // 设置导航切换
    setupNavigation();
});

function initPage() {
    // 加载模型信息
    loadModelInfo();
    
    // 设置手写数字识别功能
    setupDigitRecognition();
    
    // 设置电商销售预测功能
    setupSalesPrediction();
}

function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.model-section');
    
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            // 更新活动导航项
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            // 显示对应的模型部分
            const target = item.getAttribute('data-target');
            sections.forEach(section => {
                section.classList.remove('active');
                if (section.id === target) {
                    section.classList.add('active');
                }
            });
        });
    });
}

async function loadModelInfo() {
    try {
        const response = await fetch('/api/v1/digit-recognition/info');
        const data = await response.json();
        
        document.getElementById('model-name').textContent = data.model_name;
        document.getElementById('model-architecture').textContent = data.description;
        document.getElementById('model-input').textContent = data.input_shape;
        document.getElementById('model-classes').textContent = data.classes.join(', ');
    } catch (error) {
        console.error('加载模型信息失败:', error);
        document.getElementById('model-name').textContent = 'LeNet-5bt';
    }
    
    // 加载电商销售预测模型信息
    try {
        const response = await fetch('/api/v1/sales-prediction/info');
        const data = await response.json();
        
        document.getElementById('sales-model-type').textContent = data.description;
        document.getElementById('sales-model-algorithm').textContent = data.model_type;
        document.getElementById('sales-model-features').textContent = data.input_features || '多维特征';
        document.getElementById('sales-model-output').textContent = data.output_type || '连续值';
    } catch (error) {
        console.error('加载电商销售预测模型信息失败:', error);
        document.getElementById('sales-model-type').textContent = 'XGBoost销售预测模型';
    }
}

function setupDigitRecognition() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('digit-image');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const recognizeBtn = document.getElementById('recognize-btn');
    const clearBtn = document.getElementById('clear-image-btn');
    const processContainer = document.getElementById('process-container');
    const resultContainer = document.getElementById('digit-result');
    const resultContent = document.getElementById('digit-result-content');
    
    // 点击上传区域选择文件
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });
    
    // 文件选择事件
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            fileName.textContent = file.name;
            fileInfo.classList.add('active');
            recognizeBtn.disabled = false;
        } else {
            fileInfo.classList.remove('active');
            recognizeBtn.disabled = true;
        }
    });
    
    // 拖拽上传功能
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            const file = files[0];
            fileName.textContent = file.name;
            fileInfo.classList.add('active');
            recognizeBtn.disabled = false;
        }
    });
    
    // 清除图像
    clearBtn.addEventListener('click', () => {
        fileInput.value = '';
        fileInfo.classList.remove('active');
        recognizeBtn.disabled = true;
        processContainer.classList.remove('active');
        resultContainer.classList.remove('active');
        
        // 重置步骤状态
        resetProcessSteps();
    });
    
    // 识别按钮点击事件
    recognizeBtn.addEventListener('click', async () => {
        const file = fileInput.files[0];
        if (!file) {
            alert('请先选择一个图像文件');
            return;
        }
        
        // 显示处理过程容器
        processContainer.classList.add('active');
        resultContainer.classList.remove('active');
        
        // 重置并开始处理步骤
        resetProcessSteps();
        updateStepStatus('upload', 'completed');
        
        try {
            // 创建FormData对象
            const formData = new FormData();
            formData.append('image', file);
            
            // 更新预处理步骤
            updateStepStatus('preprocess', 'active');
            updatePreprocessDetails();
            
            // 模拟预处理时间
            await new Promise(resolve => setTimeout(resolve, 800));
            updateStepStatus('preprocess', 'completed');
            
            // 更新推理步骤
            updateStepStatus('infer', 'active');
            updateInferDetails();
            
            // 模拟推理时间
            await new Promise(resolve => setTimeout(resolve, 1200));
            updateStepStatus('infer', 'completed');
            
            // 调用API
            updateStepStatus('result', 'active');
            const response = await fetch('/api/v1/digit-recognition/predict', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                resultContent.innerHTML = formatDigitRecognitionResult(data.result);
                resultContainer.classList.add('active');
            } else {
                resultContent.textContent = `识别失败: ${data.detail || '未知错误'}`;
                resultContainer.classList.add('active');
            }
            
            updateStepStatus('result', 'completed');
        } catch (error) {
            resultContent.textContent = `识别失败: ${error.message}`;
            resultContainer.classList.add('active');
            updateStepStatus('result', 'completed');
        }
    });
}

function setupSalesPrediction() {
    const predictBtn = document.getElementById('predict-sales-btn');
    const clearBtn = document.getElementById('clear-sales-btn');
    const processContainer = document.getElementById('sales-process-container');
    const resultContainer = document.getElementById('sales-result');
    const resultContent = document.getElementById('sales-result-content');
    
    // 清空输入
    clearBtn.addEventListener('click', () => {
        document.getElementById('product-id').value = '';
        document.getElementById('store-id').value = '';
        document.getElementById('avg-monthly-sales').value = '';
        document.getElementById('last-week-sales').value = '';
        document.getElementById('promotion-flag').value = '0';
        document.getElementById('month').value = '1';
        
        processContainer.classList.remove('active');
        resultContainer.classList.remove('active');
        
        // 重置步骤状态
        resetProcessSteps('sales');
    });
    
    // 预测按钮点击事件
    predictBtn.addEventListener('click', async () => {
        // 获取输入特征
        const features = {
            product_id: document.getElementById('product-id').value || 'P001',
            store_id: document.getElementById('store-id').value || 'S001',
            avg_monthly_sales: parseFloat(document.getElementById('avg-monthly-sales').value) || 10000,
            last_week_sales: parseFloat(document.getElementById('last-week-sales').value) || 2000,
            promotion_flag: parseInt(document.getElementById('promotion-flag').value) || 0,
            month: parseInt(document.getElementById('month').value) || 1
        };
        
        // 显示处理过程容器
        processContainer.classList.add('active');
        resultContainer.classList.remove('active');
        
        // 重置并开始处理步骤
        resetProcessSteps('sales');
        updateStepStatus('input', 'completed', 'sales');
        
        try {
            // 更新特征处理步骤
            updateStepStatus('preprocess', 'active', 'sales');
            updateSalesPreprocessDetails();
            
            // 模拟预处理时间
            await new Promise(resolve => setTimeout(resolve, 800));
            updateStepStatus('preprocess', 'completed', 'sales');
            
            // 更新推理步骤
            updateStepStatus('infer', 'active', 'sales');
            updateSalesInferDetails();
            
            // 模拟推理时间
            await new Promise(resolve => setTimeout(resolve, 1200));
            updateStepStatus('infer', 'completed', 'sales');
            
            // 调用API
            updateStepStatus('result', 'active', 'sales');
            const response = await fetch('/api/v1/sales-prediction/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ features })
            });
            
            const data = await response.json();
            
            if (data.success) {
                resultContent.innerHTML = formatSalesPredictionResult(data.result);
                resultContainer.classList.add('active');
            } else {
                resultContent.textContent = `预测失败: ${data.detail || '未知错误'}`;
                resultContainer.classList.add('active');
            }
            
            updateStepStatus('result', 'completed', 'sales');
        } catch (error) {
            resultContent.textContent = `预测失败: ${error.message}`;
            resultContainer.classList.add('active');
            updateStepStatus('result', 'completed', 'sales');
        }
    });
}

function resetProcessSteps(prefix = '') {
    const selector = prefix ? `.process-step[data-step][id^="${prefix}-"] .step-icon` : '.process-step .step-icon';
    document.querySelectorAll(selector).forEach(icon => {
        icon.className = 'step-icon';
    });
    
    const detailSelector = prefix ? `.step-details[id^="${prefix}-"]` : '.step-details';
    document.querySelectorAll(detailSelector).forEach(detail => {
        detail.style.display = 'none';
    });
}

function updateStepStatus(stepId, status, prefix = '') {
    const selector = prefix ? `.process-step[data-step="${stepId}"][id^="${prefix}-"]` : `.process-step[data-step="${stepId}"]`;
    const step = document.querySelector(selector);
    if (step) {
        const icon = step.querySelector('.step-icon');
        icon.className = 'step-icon';
        if (status) {
            icon.classList.add(status);
        }
    }
}

function updatePreprocessDetails() {
    const details = document.getElementById('preprocess-details');
    details.textContent = `1. 将图像转换为灰度图\n2. 调整图像大小至28x28像素\n3. 归一化像素值到0-1范围\n4. 反转图像（适应MNIST数据集格式）\n5. 应用标准化变换`;
    details.style.display = 'block';
}

function updateInferDetails() {
    const details = document.getElementById('infer-details');
    details.textContent = `1. 使用LeNet-5bt模型进行前向传播\n2. 模型架构:\n   - 卷积层1: 32个5x5卷积核\n   - 池化层1: 2x2最大池化\n   - 卷积层2: 64个5x5卷积核\n   - 池化层2: 2x2最大池化\n   - 全连接层: 512 -> 128 -> 10神经元\n3. 应用Softmax函数获取概率分布`;
    details.style.display = 'block';
}

function updateSalesPreprocessDetails() {
    const details = document.getElementById('sales-preprocess-details');
    details.textContent = `1. 验证输入特征的完整性\n2. 将字符串特征转换为数值\n3. 标准化数值特征范围\n4. 处理缺失值和异常值\n5. 构建时间特征和滞后特征\n6. 创建周期性特征和趋势特征`;
    details.style.display = 'block';
}

function updateSalesInferDetails() {
    const details = document.getElementById('sales-infer-details');
    details.textContent = `1. 使用XGBoost回归模型进行预测\n2. 模型基于历史销售数据训练\n3. 考虑多种影响因素:\n   - 产品和店铺特征\n   - 时间和季节性因素\n   - 促销活动影响\n   - 历史销售趋势\n   - 滚动统计特征\n4. 输出连续的销售额预测值`;
    details.style.display = 'block';
}

function formatSalesPredictionResult(result) {
    if (!result) return '无结果';
    
    let output = `<div style="font-size: 1.2em; margin-bottom: 16px;">
                    <strong>预测下周销售额: ${result.predicted_sales ? result.predicted_sales.toFixed(2) : 'N/A'} 元</strong>
                  </div>
                  <div style="margin-bottom: 16px;">
                    <div>使用的特征数量: ${result.features_used || 'N/A'}</div>
                  </div>`;
    
    if (result.features) {
        output += `<div>
                    <strong>输入特征:</strong>
                    <div style="margin-top: 8px; font-family: monospace; background: var(--background-color); padding: 12px; border-radius: 4px; overflow-x: auto; border: 1px solid var(--border-color);">`;
        
        for (const [key, value] of Object.entries(result.features)) {
            output += `<div style="margin-bottom: 4px;">
                         <span style="font-weight: bold;">${key}:</span> ${value}
                       </div>`;
        }
        
        output += `</div></div>`;
    }
    
    return output;
}

function formatDigitRecognitionResult(result) {
    if (!result) return '无结果';
    
    let output = `<div style="font-size: 1.2em; margin-bottom: 16px;">
                    <strong>识别结果: ${result.predicted_digit || 'N/A'}</strong>
                  </div>
                  <div style="margin-bottom: 16px;">
                    <div>置信度: ${(result.confidence * 100).toFixed(2)}%</div>
                  </div>`;
    
    if (result.probabilities) {
        output += `<div>
                    <strong>各数字概率分布:</strong>
                    <div style="margin-top: 8px; font-family: monospace; background: var(--background-color); padding: 12px; border-radius: 4px; overflow-x: auto; border: 1px solid var(--border-color);">`;
        
        result.probabilities.forEach((prob, index) => {
            output += `<div style="margin-bottom: 4px;">
                         <span style="font-weight: bold;">${index}:</span> ${(prob * 100).toFixed(2)}%
                         <span style="float: right;">[${'█'.repeat(Math.floor(prob * 20))}${' '.repeat(20 - Math.floor(prob * 20))}]</span>
                       </div>`;
        });
        
        output += `</div></div>`;
    }
    
    return output;
}