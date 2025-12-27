document.addEventListener('DOMContentLoaded', function() {
    // 获取DOM元素
    const fileInput = document.getElementById('fileInput');
    const uploadBox = document.getElementById('uploadBox');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const exampleBtn = document.getElementById('exampleBtn');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const error = document.getElementById('error');

    // 文件拖放功能
    uploadBox.addEventListener('click', () => fileInput.click());

    uploadBox.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadBox.style.borderColor = '#667eea';
        uploadBox.style.background = '#f8f9ff';
    });

    uploadBox.addEventListener('dragleave', () => {
        uploadBox.style.borderColor = '#ddd';
        uploadBox.style.background = 'white';
    });

    uploadBox.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadBox.style.borderColor = '#ddd';
        uploadBox.style.background = 'white';

        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileSelect();
        }
    });

    fileInput.addEventListener('change', handleFileSelect);

    // 分析按钮点击
    analyzeBtn.addEventListener('click', analyzePDB);

    // 示例文件按钮（可以链接到一个示例PDB文件）
    exampleBtn.addEventListener('click', () => {
        // 这里可以链接到一个示例PDB文件
        alert('示例功能需要提供一个示例PDB文件URL');
    });

    function handleFileSelect() {
        if (fileInput.files.length > 0) {
            const fileName = fileInput.files[0].name;
            uploadBox.innerHTML = `
                <div class="upload-icon">✅</div>
                <h3>${fileName}</h3>
                <p>文件已选择，点击"开始分析"按钮</p>
            `;
            analyzeBtn.disabled = false;
        }
    }

    async function analyzePDB() {
        if (!fileInput.files.length) return;

        const file = fileInput.files[0];
        const formData = new FormData();
        formData.append('pdb', file);

        // 显示加载状态
        showLoading();

        try {
            // 更新进度条
            updateProgress(25, 1);

            const response = await axios.post('/api/analyze', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });

            // 模拟进度更新
            setTimeout(() => updateProgress(50, 2), 1000);
            setTimeout(() => updateProgress(75, 3), 2000);
            setTimeout(() => updateProgress(100, 4), 3000);

            // 显示结果
            setTimeout(() => showResults(response.data), 3500);

        } catch (err) {
            showError(err.response?.data?.error || '分析失败，请重试');
        }
    }

    function showLoading() {
        loading.classList.remove('hidden');
        results.classList.add('hidden');
        error.classList.add('hidden');
    }

    function updateProgress(percent, step) {
        const progress = document.querySelector('.progress');
        const steps = document.querySelectorAll('.step');

        progress.style.width = `${percent}%`;

        steps.forEach((s, i) => {
            if (i < step) {
                s.classList.add('active');
            } else {
                s.classList.remove('active');
            }
        });
    }

    function showResults(data) {
        loading.classList.add('hidden');
        results.classList.remove('hidden');

        // 更新风险等级
        const riskLevel = document.getElementById('riskLevel');
        const riskScore = document.getElementById('riskScore');
        const riskProgress = document.getElementById('riskProgress');

        riskLevel.textContent = data.risk_assessment.risk_level;
        riskLevel.style.backgroundColor = getRiskColor(data.risk_assessment.risk_level);

        riskScore.textContent = `${(data.risk_assessment.total_risk_score * 100).toFixed(2)}%`;
        riskProgress.style.width = `${data.risk_assessment.total_risk_score * 100}%`;
        riskProgress.style.backgroundColor = getRiskColor(data.risk_assessment.risk_level);

        // 更新风险分解
        const breakdownGrid = document.getElementById('breakdownGrid');
        breakdownGrid.innerHTML = '';

        for (const [category, score] of Object.entries(data.risk_assessment.risk_breakdown)) {
            const item = document.createElement('div');
            item.className = 'breakdown-item';
            item.innerHTML = `
                <h4>${formatCategoryName(category)}</h4>
                <div class="score">${(score * 100).toFixed(2)}%</div>
            `;
            breakdownGrid.appendChild(item);
        }

        // 更新关键发现
        const findingsList = document.getElementById('findingsList');
        findingsList.innerHTML = '';

        if (data.risk_assessment.key_findings && data.risk_assessment.key_findings.length > 0) {
            data.risk_assessment.key_findings.forEach(finding => {
                const item = document.createElement('div');
                item.className = 'finding-item';
                item.textContent = finding;
                findingsList.appendChild(item);
            });
        } else {
            const item = document.createElement('div');
            item.className = 'finding-item';
            item.textContent = '未发现显著风险因素';
            findingsList.appendChild(item);
        }

        // 添加下载按钮功能
        document.getElementById('downloadHtmlBtn').onclick = () => {
            downloadReport(data.report_html, 'report.html', 'text/html');
        };

        document.getElementById('downloadTextBtn').onclick = () => {
            downloadReport(data.text_summary, 'summary.txt', 'text/plain');
        };
    }

    function showError(message) {
        loading.classList.add('hidden');
        error.classList.remove('hidden');
        document.getElementById('errorMessage').textContent = message;
    }

    function getRiskColor(level) {
        switch(level) {
            case '高风险': return '#dc3545';
            case '中风险': return '#ffc107';
            case '低风险': return '#28a745';
            default: return '#6c757d';
        }
    }

    function formatCategoryName(category) {
        return category.replace(/_/g, ' ')
                      .split(' ')
                      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
                      .join(' ');
    }

    function downloadReport(content, filename, type) {
        const blob = new Blob([content], { type });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
});