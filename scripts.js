// ============================================================================
// ROBUST LOSSLESS WATERMARKING - JAVASCRIPT
// ============================================================================

const API_URL = 'http://localhost:5001';

// ============================================================================
// TAB MANAGEMENT
// ============================================================================

function switchTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// ============================================================================
// SLIDER UPDATES
// ============================================================================

function updateThreshold() {
    const value = document.getElementById('threshold').value;
    document.getElementById('thresholdValue').textContent = value + '%';
}

function updateIntensity() {
    const value = document.getElementById('intensity').value;
    document.getElementById('intensityValue').textContent = value + '%';
}

// ============================================================================
// CREATE WATERMARK
// ============================================================================

async function createWatermark() {
    const text = document.getElementById('originalText').value.trim();

    if (!text) {
        alert('Please enter text to watermark');
        return;
    }

    const resultDiv = document.getElementById('createResult');
    resultDiv.innerHTML = '<div class="loading active"><div class="spinner"></div><p style="margin-top: 15px; color: #666;">Creating robust watermark...</p></div>';

    try {
        const response = await fetch(`${API_URL}/api/watermark/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: text,
                user_id: 'default',
                metadata: { created_at: new Date().toISOString() }
            })
        });

        const data = await response.json();

        if (data.success) {
            const cert = data.certificate;
            const stats = data.stats;

            resultDiv.innerHTML = `
                <div class="result-box success">
                    <span class="badge badge-success">✅ ROBUST WATERMARK CREATED</span>
                    <p><strong>${data.message}</strong></p>
                </div>

                <div class="text-comparison">
                    <div class="text-box">
                        <h3>📄 Original Text</h3>
                        <p>${text}</p>
                    </div>
                    <div class="text-box">
                        <h3>🔐 Watermarked Text</h3>
                        <p style="color: #28a745; font-weight: 600;">${data.watermarked_text}</p>
                        <small style="color: #666;">☑️ 100% Identical!</small>
                    </div>
                </div>

                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-label">Changes Made</div>
                        <div class="stat-value" style="color: #28a745;">0</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Text Preserved</div>
                        <div class="stat-value" style="color: #28a745;">100%</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Word Count</div>
                        <div class="stat-value">${stats.word_count}</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Attack Resistance</div>
                        <div class="stat-value" style="color: #667eea; font-size: 18px;">${stats.attack_resistance.toUpperCase()}</div>
                    </div>
                </div>

                <div class="certificate">
                    <h3>📜 Watermark Certificate</h3>
                    <div style="margin-bottom: 10px;"><strong>Signature:</strong> ${cert.signature}</div>
                    <div style="margin-bottom: 10px;"><strong>Text Hash:</strong> ${cert.text_hash}</div>
                    <div style="margin-bottom: 10px;"><strong>Timestamp:</strong> ${new Date(cert.timestamp * 1000).toLocaleString()}</div>
                    <div style="margin-bottom: 10px;"><strong>Version:</strong> ${cert.watermark_version}</div>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${data.error}</div>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${error.message}<br><small>Make sure the backend is running on port 5001</small></div>`;
    }
}

// ============================================================================
// DETECT WATERMARK
// ============================================================================

async function detectWatermark() {
    const text = document.getElementById('detectText').value.trim();
    const threshold = parseFloat(document.getElementById('threshold').value) / 100;

    if (!text) {
        alert('Please enter text to check');
        return;
    }

    const resultDiv = document.getElementById('detectResult');
    const chartsDiv = document.getElementById('detectCharts');
    resultDiv.innerHTML = '<div class="loading active"><div class="spinner"></div><p style="margin-top: 15px; color: #666;">Detecting watermark with statistical analysis...</p></div>';
    chartsDiv.innerHTML = '';

    try {
        const response = await fetch(`${API_URL}/api/watermark/detect`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text, threshold: threshold })
        });

        const data = await response.json();

        if (data.success) {
            const detected = data.is_watermarked;
            const details = data.details;

            if (detected) {
                const sim = details.comparison_details ? details.comparison_details.layer_scores : {};
                const attack = details.attack_analysis;
                const stats = details.statistical_analysis;
                const beforeAfter = details.before_after_comparison;

                resultDiv.innerHTML = `
                    <div class="result-box success">
                        <span class="badge badge-success">✅ WATERMARK DETECTED</span>
                        <p><strong>Confidence: ${Math.min(details.confidence * 100, 100).toFixed(1)}%</strong></p>
                    </div>

                    <div class="statistical-box">
                        <h3>📊 Statistical Analysis</h3>
                        <div class="stat-row">
                            <span class="stat-name">Z-Score</span>
                            <span class="stat-num">${stats.z_score}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-name">P-Value</span>
                            <span class="stat-num">${stats.p_value}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-name">Significance</span>
                            <span class="stat-num">${stats.significance.replace(/_/g, ' ').toUpperCase()}</span>
                        </div>
                    </div>

                    ${details.ensemble_confidence ? `
                    <div class="statistical-box" style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%);">
                        <h3>🗳️ Ensemble Voting Results</h3>
                        <div class="stat-row">
                            <span class="stat-name">Layers Matched</span>
                            <span class="stat-num">${details.ensemble_confidence.passed_layers} / ${details.ensemble_confidence.total_layers}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-name">Ensemble Score</span>
                            <span class="stat-num">${(details.ensemble_confidence.ensemble_score * 100).toFixed(1)}%</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-name">Weighted Average</span>
                            <span class="stat-num">${(details.ensemble_confidence.weighted_average * 100).toFixed(1)}%</span>
                        </div>
                    </div>
                    ` : ''}

                    ${details.threshold_info && details.threshold_info.threshold_adjusted ? `
                    <div class="alert alert-info" style="margin-top: 20px;">
                        <strong>🎯 Adaptive Threshold Applied:</strong>
                        ${details.threshold_info.robust_layers_matched} robust layers matched,
                        threshold lowered from ${(details.threshold_info.original_threshold * 100).toFixed(0)}%
                        to ${(details.threshold_info.adaptive_threshold * 100).toFixed(0)}%
                        for better attack resistance.
                    </div>
                    ` : ''}

                    <div style="margin-top: 20px;">
                        <h3 style="color: #333; margin-bottom: 10px;">Similarity Score</h3>
                        <div class="similarity-bar">
                            <div class="similarity-fill" style="width: ${Math.min(details.confidence * 100, 100)}%">
                                ${Math.min(details.confidence * 100, 100).toFixed(1)}%
                            </div>
                        </div>
                    </div>

                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-label">Overall Confidence</div>
                            <div class="stat-value" style="color: #28a745;">${Math.min(details.confidence * 100, 100).toFixed(0)}%</div>
                        </div>
                        ${sim.minhash_5 ? `
                        <div class="stat-card">
                            <div class="stat-label">MinHash-5 Similarity</div>
                            <div class="stat-value">${(sim.minhash_5 * 100).toFixed(0)}%</div>
                        </div>
                        ` : ''}
                        <div class="stat-card">
                            <div class="stat-label">Preservation Rate</div>
                            <div class="stat-value">${attack.preservation_rate.toFixed(0)}%</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-label">Attack Severity</div>
                            <div class="stat-value" style="color: ${attack.severity === 'low' ? '#28a745' : attack.severity === 'medium' ? '#ffc107' : attack.severity === 'high' ? '#fd7e14' : '#dc3545'}; font-size: 18px;">
                                ${attack.severity.toUpperCase()}
                            </div>
                        </div>
                    </div>
                `;

                // Add before/after comparison
                if (beforeAfter) {
                    resultDiv.innerHTML += createBeforeAfterHTML(beforeAfter);
                }

                // Create comprehensive charts with all available data
                createAllDetectionCharts(chartsDiv, sim, stats, attack, details);
            } else {
                const stats = details.statistical_analysis;

                // Check if it's because no watermarks are registered
                if (stats.significance === 'no_watermarks_registered') {
                    resultDiv.innerHTML = `
                        <div class="result-box error">
                            <span class="badge badge-danger">⚠️ NO WATERMARKS REGISTERED</span>
                            <p>${details.message}</p>
                            <p style="margin-top: 10px;">
                                <strong>Tip:</strong> Go to the "Create" tab and watermark some text first, then try detection again.
                            </p>
                        </div>
                    `;
                } else {
                    resultDiv.innerHTML = `
                        <div class="result-box error">
                            <span class="badge badge-danger">❌ NO WATERMARK DETECTED</span>
                            <p>Confidence: ${(details.confidence * 100).toFixed(1)}% (below ${(threshold * 100).toFixed(0)}% threshold)</p>
                        </div>

                        <div class="statistical-box">
                            <h3>📊 Statistical Analysis</h3>
                            <div class="stat-row">
                                <span class="stat-name">Z-Score</span>
                                <span class="stat-num">${stats.z_score}</span>
                            </div>
                            <div class="stat-row">
                                <span class="stat-name">P-Value</span>
                                <span class="stat-num">${stats.p_value}</span>
                            </div>
                            <div class="stat-row">
                                <span class="stat-name">Significance</span>
                                <span class="stat-num">${stats.significance.replace(/_/g, ' ').toUpperCase()}</span>
                            </div>
                        </div>
                    `;
                }
            }
        } else {
            resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${data.error}</div>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${error.message}</div>`;
    }
}

// ============================================================================
// TEST ATTACK
// ============================================================================

async function testAttack() {
    const text = document.getElementById('testText').value.trim();
    const attackType = document.getElementById('attackType').value;
    const intensity = parseFloat(document.getElementById('intensity').value) / 100;
    const threshold = 0.65;

    if (!text) {
        alert('Please enter text to test');
        return;
    }

    const resultDiv = document.getElementById('testResult');
    const chartsDiv = document.getElementById('testCharts');
    resultDiv.innerHTML = '<div class="loading active"><div class="spinner"></div><p style="margin-top: 15px; color: #666;">Launching attack and testing detection...</p></div>';
    chartsDiv.innerHTML = '';

    try {
        const response = await fetch(`${API_URL}/api/watermark/test-attack`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: text,
                attack_type: attackType,
                intensity: intensity,
                threshold: threshold
            })
        });

        const data = await response.json();

        if (data.success) {
            const detected = data.is_detected;
            const attack = data.attack_analysis;
            const details = data.detection_details;
            const stats = details.statistical_analysis || {};
            const ensemble = details.ensemble_confidence || null;

            // Check if attack was extreme (>80% change)
            const isExtremeAttack = attack.total_change_rate > 80;

            resultDiv.innerHTML = `
                ${isExtremeAttack ? `
                <div class="alert" style="background: #fff3cd; border: 2px solid #ffc107; color: #856404; margin-bottom: 15px;">
                    <strong>⚠️ EXTREME ATTACK DETECTED (${attack.total_change_rate.toFixed(1)}% change)</strong><br>
                    This attack deleted/changed ${attack.total_change_rate.toFixed(0)}% of the text.
                    Watermarks have limits - attacks >90% typically destroy all fingerprints.
                    ${attack.deletion_rate > 90 ? '<br><strong>Note:</strong> >90% deletion makes detection nearly impossible for any watermarking system.' : ''}
                </div>
                ` : ''}

                <div class="result-box ${detected ? 'success' : 'error'}">
                    <span class="badge ${detected ? 'badge-success' : 'badge-danger'}">
                        ${detected ? '✅ WATERMARK SURVIVED ATTACK' : '❌ WATERMARK NOT DETECTED'}
                    </span>
                    <p><strong>Attack: ${attackType} (${(intensity * 100).toFixed(0)}% intensity)</strong></p>
                    <p>Detection Confidence: ${Math.min(details.confidence * 100, 100).toFixed(1)}%</p>
                    ${data.llm_used ? '<p style="color: #667eea;">🤖 LLM-powered attack used</p>' : '<p style="color: #666;">📝 Rule-based attack used</p>'}
                </div>

                <div class="statistical-box">
                    <h3>📊 Statistical Analysis</h3>
                    <div class="stat-row">
                        <span class="stat-name">Z-Score</span>
                        <span class="stat-num">${stats.z_score || 'N/A'}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-name">P-Value</span>
                        <span class="stat-num">${stats.p_value || 'N/A'}</span>
                    </div>
                </div>

                ${ensemble ? `
                <div class="statistical-box" style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%);">
                    <h3>🗳️ Ensemble Voting</h3>
                    <div class="stat-row">
                        <span class="stat-name">Layers Matched</span>
                        <span class="stat-num">${ensemble.passed_layers} / ${ensemble.total_layers}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-name">Ensemble Score</span>
                        <span class="stat-num">${(ensemble.ensemble_score * 100).toFixed(1)}%</span>
                    </div>
                </div>
                ` : ''}

                <div class="text-comparison">
                    <div class="text-box">
                        <h3>📄 Original Text</h3>
                        <p>${data.original_text}</p>
                    </div>
                    <div class="text-box">
                        <h3>⚔️ Attacked Text</h3>
                        <p style="color: #dc3545;">${data.attacked_text}</p>
                    </div>
                </div>

                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-label">Words Deleted</div>
                        <div class="stat-value" style="color: #dc3545;">${attack.deletions}</div>
                        <small>${attack.deletion_rate.toFixed(1)}%</small>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Words Inserted</div>
                        <div class="stat-value" style="color: #ffc107;">${attack.insertions}</div>
                        <small>${attack.insertion_rate.toFixed(1)}%</small>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Words Substituted</div>
                        <div class="stat-value" style="color: #fd7e14;">${attack.substitutions}</div>
                        <small>${attack.substitution_rate.toFixed(1)}%</small>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Words Preserved</div>
                        <div class="stat-value" style="color: #28a745;">${attack.unchanged}</div>
                        <small>${attack.preservation_rate.toFixed(1)}%</small>
                    </div>
                </div>
            `;

            // Create comprehensive attack analysis charts
            createAllAttackCharts(chartsDiv, attack, details, data);
        } else {
            resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${data.error}</div>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${error.message}</div>`;
    }
}

// ============================================================================
// ANALYZE ROBUSTNESS
// ============================================================================

async function analyzeRobustness() {
    const text = document.getElementById('analysisText').value.trim();

    if (!text) {
        alert('Please enter text to analyze');
        return;
    }

    const loadingDiv = document.getElementById('analysisLoading');
    const resultDiv = document.getElementById('analysisResult');
    const chartsDiv = document.getElementById('analysisCharts');

    loadingDiv.style.display = 'block';
    resultDiv.innerHTML = '';
    chartsDiv.innerHTML = '';

    try {
        const response = await fetch(`${API_URL}/api/watermark/analyze-robustness`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text, threshold: 0.65 })
        });

        const data = await response.json();

        if (data.success) {
            const successRate = (data.overall_success_rate * 100).toFixed(1);

            resultDiv.innerHTML = `
                <div class="result-box success">
                    <h3 style="color: #28a745; margin-bottom: 15px;">📊 Robustness Analysis Complete</h3>
                    <p><strong>Overall Success Rate: ${successRate}%</strong></p>
                    <p>Tests Run: ${data.total_tests}</p>
                </div>

                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-label">Paraphrase Resistance</div>
                        <div class="stat-value">${(data.success_by_attack.paraphrase * 100).toFixed(0)}%</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Deletion Resistance</div>
                        <div class="stat-value">${(data.success_by_attack.deletion * 100).toFixed(0)}%</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Insertion Resistance</div>
                        <div class="stat-value">${(data.success_by_attack.insertion * 100).toFixed(0)}%</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Combined Resistance</div>
                        <div class="stat-value">${(data.success_by_attack.combined * 100).toFixed(0)}%</div>
                    </div>
                </div>
            `;

            // Create comprehensive charts
            createRobustnessCharts(chartsDiv, data.results, data.success_by_attack);
        } else {
            resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${data.error}</div>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="result-box error"><strong>❌ Error:</strong> ${error.message}</div>`;
    } finally {
        loadingDiv.style.display = 'none';
    }
}

// ============================================================================
// COMPREHENSIVE CHART CREATION - ALL VISUALIZATIONS
// ============================================================================

function createAllDetectionCharts(container, similarity, stats, attack, details) {
    container.innerHTML = '';

    // Create main grid for all charts
    const mainGrid = document.createElement('div');
    mainGrid.style.cssText = 'display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;';
    container.appendChild(mainGrid);

    // 1. Multi-Layer Similarity Breakdown (10 layers)
    createMultiLayerSimilarityChart(mainGrid, similarity);

    // 2. Z-Score Distribution Curve
    createZScoreChart(mainGrid, stats);

    // 3. P-Value Significance Levels
    createPValueChart(mainGrid, stats);

    // 4. Attack Breakdown Pie Chart
    createAttackPieChart(mainGrid, attack);

    // 5. Layer Voting Results
    if (details.ensemble_confidence) {
        createLayerVotingChart(mainGrid, details.ensemble_confidence, similarity);
    }

    // 6. Weighted Scores Contribution
    if (details.comparison_details && details.comparison_details.weighted_scores) {
        createWeightedContributionChart(mainGrid, details.comparison_details.weighted_scores);
    }

    // 7. Robust vs Fragile Layers Comparison
    createRobustVsFragileChart(mainGrid, similarity);

    // 8. Attack Impact Heatmap
    createAttackImpactChart(mainGrid, attack);

    // 9. Confidence Evolution (if threshold info available)
    if (details.threshold_info) {
        createThresholdComparisonChart(mainGrid, details);
    }

    // 10. Statistical Significance Gauge
    createSignificanceGauge(mainGrid, stats);
}

// Chart 1: Multi-Layer Similarity (Enhanced)
function createMultiLayerSimilarityChart(container, similarity) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🎯 19-Layer Similarity Breakdown</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const layers = [
        'MinHash-3', 'MinHash-5', 'MinHash-7',
        'Char 2-gram', 'Char 3-gram', 'Char 4-gram',
        'Word 2-gram', 'Word 3-gram', 'Word 4-gram',
        'Skip 2-1', 'Skip 3-1',
        'SimHash-64', 'SimHash-128',
        'Sentence', 'Word Pos', 'Lexical',
        'Char Dist', 'Top Words', 'Statistical'
    ];

    const scores = [
        Math.min((similarity.minhash_3 || 0) * 100, 100),
        Math.min((similarity.minhash_5 || 0) * 100, 100),
        Math.min((similarity.minhash_7 || 0) * 100, 100),
        Math.min((similarity.char_2gram || 0) * 100, 100),
        Math.min((similarity.char_3gram || 0) * 100, 100),
        Math.min((similarity.char_4gram || 0) * 100, 100),
        Math.min((similarity.word_2gram || 0) * 100, 100),
        Math.min((similarity.word_3gram || 0) * 100, 100),
        Math.min((similarity.word_4gram || 0) * 100, 100),
        Math.min((similarity.skipgram_2_1 || 0) * 100, 100),
        Math.min((similarity.skipgram_3_1 || 0) * 100, 100),
        Math.min((similarity.simhash_64 || 0) * 100, 100),
        Math.min((similarity.simhash_128 || 0) * 100, 100),
        Math.min((similarity.sentence_pattern || 0) * 100, 100),
        Math.min((similarity.word_position || 0) * 100, 100),
        Math.min((similarity.lexical || 0) * 100, 100),
        Math.min((similarity.char_dist || 0) * 100, 100),
        Math.min((similarity.top_words || 0) * 100, 100),
        Math.min((similarity.statistical || 0) * 100, 100)
    ];

    // Color code by robustness
    const colors = scores.map((score, idx) => {
        // Robust layers (MinHash, SimHash)
        if (idx < 3 || idx === 11 || idx === 12) return score >= 50 ? '#28a745' : score >= 30 ? '#ffc107' : '#dc3545';
        // Semi-robust (Char n-grams)
        if (idx >= 3 && idx < 6) return score >= 40 ? '#17a2b8' : score >= 20 ? '#fd7e14' : '#dc3545';
        // Fragile (everything else)
        return score >= 30 ? '#6c757d' : '#dc3545';
    });

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: layers,
            datasets: [{
                label: 'Similarity (%)',
                data: scores,
                backgroundColor: colors
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Similarity: ${context.parsed.x.toFixed(1)}%`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    title: { display: true, text: 'Similarity (%)' },
                    grid: {
                        color: function(context) {
                            if (context.tick.value === 30) return '#ffc107';
                            if (context.tick.value === 50) return '#28a745';
                            return 'rgba(0,0,0,0.1)';
                        },
                        lineWidth: function(context) {
                            if (context.tick.value === 30 || context.tick.value === 50) return 2;
                            return 1;
                        }
                    }
                }
            }
        }
    });
}

// Chart 2: Z-Score Distribution
function createZScoreChart(container, stats) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">📈 Z-Score Distribution (Normal Curve)</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    // Generate normal distribution
    const points = [];
    for (let x = -4; x <= 4; x += 0.05) {
        const y = (1 / Math.sqrt(2 * Math.PI)) * Math.exp(-0.5 * x * x);
        points.push({ x: x, y: y });
    }

    new Chart(canvas, {
        type: 'line',
        data: {
            datasets: [{
                label: 'Normal Distribution',
                data: points,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 0
            }, {
                label: 'Your Z-Score',
                data: [
                    { x: stats.z_score, y: 0 },
                    { x: stats.z_score, y: 0.4 }
                ],
                borderColor: stats.z_score >= 1.96 ? '#28a745' : stats.z_score >= 1.64 ? '#ffc107' : '#dc3545',
                borderWidth: 3,
                pointRadius: 5,
                pointBackgroundColor: stats.z_score >= 1.96 ? '#28a745' : '#dc3545'
            }, {
                label: 'α = 0.05 (1.96)',
                data: [
                    { x: 1.96, y: 0 },
                    { x: 1.96, y: 0.4 }
                ],
                borderColor: '#ffc107',
                borderWidth: 2,
                borderDash: [5, 5],
                pointRadius: 0
            }, {
                label: 'α = 0.01 (2.58)',
                data: [
                    { x: 2.58, y: 0 },
                    { x: 2.58, y: 0.4 }
                ],
                borderColor: '#28a745',
                borderWidth: 2,
                borderDash: [5, 5],
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    type: 'linear',
                    title: { display: true, text: 'Z-Score' },
                    min: -4,
                    max: 4
                },
                y: {
                    title: { display: true, text: 'Probability Density' },
                    min: 0,
                    max: 0.45
                }
            },
            plugins: {
                tooltip: {
                    enabled: true,
                    callbacks: {
                        title: function() {
                            return `Z-Score: ${stats.z_score}`;
                        },
                        label: function(context) {
                            if (context.datasetIndex === 1) {
                                return `P-value: ${stats.p_value}`;
                            }
                            return context.dataset.label;
                        }
                    }
                }
            }
        }
    });
}

// Chart 3: P-Value Significance
function createPValueChart(container, stats) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">📊 P-Value vs Significance Levels</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Your P-Value', 'α = 0.05', 'α = 0.01', 'α = 0.001'],
            datasets: [{
                label: 'P-Value',
                data: [stats.p_value, 0.05, 0.01, 0.001],
                backgroundColor: [
                    stats.p_value < 0.001 ? '#28a745' : stats.p_value < 0.01 ? '#20c997' : stats.p_value < 0.05 ? '#ffc107' : '#dc3545',
                    '#e9ecef',
                    '#e9ecef',
                    '#e9ecef'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                annotation: {
                    annotations: {
                        line1: {
                            type: 'line',
                            yMin: 0.05,
                            yMax: 0.05,
                            borderColor: '#ffc107',
                            borderWidth: 2,
                            borderDash: [5, 5]
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'P-Value (log scale)' },
                    type: 'logarithmic'
                }
            }
        }
    });
}

// Chart 4: Attack Breakdown Pie
function createAttackPieChart(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">⚔️ Attack Composition</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: ['Preserved', 'Deleted', 'Inserted', 'Substituted'],
            datasets: [{
                data: [
                    attack.preservation_rate,
                    attack.deletion_rate,
                    attack.insertion_rate,
                    attack.substitution_rate
                ],
                backgroundColor: ['#28a745', '#dc3545', '#ffc107', '#fd7e14'],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: ${context.parsed.toFixed(1)}%`;
                        }
                    }
                }
            }
        }
    });
}

// Chart 5: Layer Voting Results
function createLayerVotingChart(container, ensemble, similarity) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🗳️ Layer Voting Results</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    // Count layers by vote
    const passed = ensemble.passed_layers;
    const failed = ensemble.total_layers - passed;

    new Chart(canvas, {
        type: 'pie',
        data: {
            labels: [`Matched (${passed})`, `Not Matched (${failed})`],
            datasets: [{
                data: [passed, failed],
                backgroundColor: ['#28a745', '#dc3545'],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const percentage = (context.parsed / ensemble.total_layers * 100).toFixed(1);
                            return `${context.label}: ${percentage}%`;
                        }
                    }
                }
            }
        }
    });
}

// Chart 6: Weighted Score Contribution
function createWeightedContributionChart(container, weighted) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">⚖️ Weighted Layer Contributions</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const sortedEntries = Object.entries(weighted).sort((a, b) => b[1] - a[1]);
    const labels = sortedEntries.map(([key]) => key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()));
    const values = sortedEntries.map(([, val]) => val * 100);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Contribution (%)',
                data: values,
                backgroundColor: values.map(v => v > 10 ? '#667eea' : v > 5 ? '#17a2b8' : v > 2 ? '#ffc107' : '#6c757d')
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    title: { display: true, text: 'Contribution to Final Score (%)' }
                }
            }
        }
    });
}

// Chart 7: Robust vs Fragile Layers
function createRobustVsFragileChart(container, similarity) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🛡️ Robust vs Fragile Layer Performance</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const robustLayers = [
        similarity.minhash_3 || 0,
        similarity.minhash_5 || 0,
        similarity.minhash_7 || 0,
        similarity.simhash_64 || 0,
        similarity.simhash_128 || 0
    ];

    const fragileLayers = [
        similarity.word_2gram || 0,
        similarity.word_3gram || 0,
        similarity.word_4gram || 0,
        similarity.sentence_pattern || 0,
        similarity.word_position || 0
    ];

    const robustAvg = robustLayers.reduce((a, b) => a + b, 0) / robustLayers.length;
    const fragileAvg = fragileLayers.reduce((a, b) => a + b, 0) / fragileLayers.length;

    new Chart(canvas, {
        type: 'radar',
        data: {
            labels: ['MinHash-3', 'MinHash-5', 'MinHash-7', 'SimHash-64', 'SimHash-128'],
            datasets: [{
                label: 'Robust Layers',
                data: robustLayers.map(v => v * 100),
                backgroundColor: 'rgba(40, 167, 69, 0.2)',
                borderColor: '#28a745',
                borderWidth: 2,
                pointBackgroundColor: '#28a745'
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        stepSize: 20
                    }
                }
            }
        }
    });
}

// Chart 8: Attack Impact Heatmap
function createAttackImpactChart(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🔥 Attack Impact Analysis</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Deletions', 'Insertions', 'Substitutions', 'Preserved'],
            datasets: [{
                label: 'Word Count',
                data: [attack.deletions, attack.insertions, attack.substitutions, attack.unchanged],
                backgroundColor: ['#dc3545', '#ffc107', '#fd7e14', '#28a745']
            }, {
                label: 'Percentage',
                data: [attack.deletion_rate, attack.insertion_rate, attack.substitution_rate, attack.preservation_rate],
                type: 'line',
                borderColor: '#667eea',
                borderWidth: 2,
                fill: false,
                yAxisID: 'y2'
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    position: 'left',
                    title: { display: true, text: 'Word Count' }
                },
                y2: {
                    beginAtZero: true,
                    position: 'right',
                    title: { display: true, text: 'Percentage (%)' },
                    grid: { drawOnChartArea: false }
                }
            }
        }
    });
}

// Chart 9: Threshold Comparison
function createThresholdComparisonChart(container, details) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🎯 Adaptive Threshold Effect</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const threshold = details.threshold_info;

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Original Threshold', 'Adaptive Threshold', 'Your Score'],
            datasets: [{
                label: 'Threshold (%)',
                data: [
                    threshold.original_threshold * 100,
                    threshold.adaptive_threshold * 100,
                    details.confidence * 100
                ],
                backgroundColor: ['#6c757d', '#ffc107', details.confidence >= threshold.adaptive_threshold ? '#28a745' : '#dc3545']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: { display: true, text: 'Percentage (%)' }
                }
            }
        }
    });
}

// Chart 10: Significance Gauge
function createSignificanceGauge(container, stats) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🎚️ Statistical Significance Level</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    let significanceValue;
    if (stats.significance === 'extremely_significant' || stats.significance === 'very_highly_significant') {
        significanceValue = 100;
    } else if (stats.significance === 'highly_significant') {
        significanceValue = 80;
    } else if (stats.significance === 'significant') {
        significanceValue = 60;
    } else {
        significanceValue = 30;
    }

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: ['Significance', 'Remaining'],
            datasets: [{
                data: [significanceValue, 100 - significanceValue],
                backgroundColor: [
                    significanceValue >= 80 ? '#28a745' : significanceValue >= 60 ? '#ffc107' : '#dc3545',
                    '#e9ecef'
                ],
                borderWidth: 0,
                circumference: 180,
                rotation: 270
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            if (context.dataIndex === 0) {
                                return `Significance: ${stats.significance.replace(/_/g, ' ').toUpperCase()}`;
                            }
                            return '';
                        }
                    }
                }
            }
        }
    });
}

function createSimilarityChart(container, similarity) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">Multi-Layer Similarity Breakdown (10 Layers)</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    // Extract layer scores - handle both old and new format
    let scores;
    if (similarity.minhash_similarity !== undefined) {
        // Old format
        scores = {
            'MinHash-5': similarity.minhash_similarity * 100,
            'Word 3-gram': similarity.word_3gram_similarity * 100,
            'Char 5-gram': similarity.char_5gram_similarity * 100,
            'Top Words': similarity.top_words_overlap * 100,
            'Length': similarity.length_similarity * 100
        };
    } else {
        // New format - layer_scores
        scores = {
            'MinHash-3': (similarity.minhash_3 || 0) * 100,
            'MinHash-5': (similarity.minhash_5 || 0) * 100,
            'MinHash-7': (similarity.minhash_7 || 0) * 100,
            'Char 2-gram': (similarity.char_2gram || 0) * 100,
            'Char 3-gram': (similarity.char_3gram || 0) * 100,
            'Word 2-gram': (similarity.word_2gram || 0) * 100,
            'Word 3-gram': (similarity.word_3gram || 0) * 100,
            'SimHash-64': (similarity.simhash_64 || 0) * 100,
            'SimHash-128': (similarity.simhash_128 || 0) * 100,
            'Sentence Pattern': (similarity.sentence_pattern || 0) * 100
        };
    }

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: Object.keys(scores),
            datasets: [{
                label: 'Similarity Score (%)',
                data: Object.values(scores),
                backgroundColor: [
                    '#667eea', '#28a745', '#17a2b8',
                    '#ffc107', '#fd7e14', '#6c757d',
                    '#e83e8c', '#20c997', '#6610f2', '#dc3545'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: { display: true, text: 'Similarity (%)' }
                }
            }
        }
    });
}

function createZScoreChart(container, stats) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">Z-Score Distribution</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    // Generate normal distribution curve
    const points = [];
    for (let x = -4; x <= 4; x += 0.1) {
        const y = (1 / Math.sqrt(2 * Math.PI)) * Math.exp(-0.5 * x * x);
        points.push({ x: x, y: y });
    }

    new Chart(canvas, {
        type: 'line',
        data: {
            datasets: [{
                label: 'Normal Distribution',
                data: points,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 0
            }, {
                label: 'Your Z-Score',
                data: [
                    { x: stats.z_score, y: 0 },
                    { x: stats.z_score, y: 0.4 }
                ],
                borderColor: stats.z_score >= 1.96 ? '#28a745' : '#dc3545',
                borderWidth: 3,
                pointRadius: 0
            }, {
                label: 'Significance (1.96)',
                data: [
                    { x: 1.96, y: 0 },
                    { x: 1.96, y: 0.4 }
                ],
                borderColor: '#ffc107',
                borderWidth: 2,
                borderDash: [5, 5],
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    type: 'linear',
                    title: { display: true, text: 'Z-Score' },
                    min: -4,
                    max: 4
                },
                y: {
                    title: { display: true, text: 'Probability Density' },
                    min: 0,
                    max: 0.45
                }
            }
        }
    });
}

function createPValueChart(container, stats) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">P-Value Significance</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['P-Value', 'α = 0.05', 'α = 0.01', 'α = 0.001'],
            datasets: [{
                label: 'Significance Level',
                data: [stats.p_value, 0.05, 0.01, 0.001],
                backgroundColor: [
                    stats.p_value < 0.001 ? '#28a745' : stats.p_value < 0.01 ? '#ffc107' : stats.p_value < 0.05 ? '#fd7e14' : '#dc3545',
                    '#e9ecef',
                    '#e9ecef',
                    '#e9ecef'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'P-Value' }
                }
            }
        }
    });
}

function createAttackPieChart(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">Attack Analysis</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: ['Preserved', 'Deleted', 'Inserted', 'Substituted'],
            datasets: [{
                data: [attack.preservation_rate, attack.deletion_rate, attack.insertion_rate, attack.substitution_rate],
                backgroundColor: ['#28a745', '#dc3545', '#ffc107', '#fd7e14']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

function createAttackBreakdownChart(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">Attack Breakdown</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Deletions', 'Insertions', 'Substitutions', 'Unchanged'],
            datasets: [{
                label: 'Word Count',
                data: [attack.deletions, attack.insertions, attack.substitutions, attack.unchanged],
                backgroundColor: ['#dc3545', '#ffc107', '#fd7e14', '#28a745']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Number of Words' }
                }
            }
        }
    });
}

function createRobustnessCharts(container, results, successByAttack) {
    // Chart 1: Success rate by attack type
    const chart1Div = document.createElement('div');
    chart1Div.className = 'chart-container';
    chart1Div.innerHTML = '<div class="chart-title">Detection Success Rate by Attack Type</div>';

    const canvas1 = document.createElement('canvas');
    chart1Div.appendChild(canvas1);
    container.appendChild(chart1Div);

    new Chart(canvas1, {
        type: 'bar',
        data: {
            labels: Object.keys(successByAttack).map(k => k.charAt(0).toUpperCase() + k.slice(1)),
            datasets: [{
                label: 'Success Rate (%)',
                data: Object.values(successByAttack).map(v => v * 100),
                backgroundColor: '#667eea'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: { display: true, text: 'Success Rate (%)' }
                }
            }
        }
    });

    // Chart 2: Detection confidence vs intensity
    const chart2Div = document.createElement('div');
    chart2Div.className = 'chart-container';
    chart2Div.innerHTML = '<div class="chart-title">Detection Confidence vs Attack Intensity</div>';

    const canvas2 = document.createElement('canvas');
    chart2Div.appendChild(canvas2);
    container.appendChild(chart2Div);

    const attackTypes = [...new Set(results.map(r => r.attack_type))];
    const datasets = attackTypes.map((type, idx) => {
        const typeResults = results.filter(r => r.attack_type === type);
        const colors = ['#667eea', '#28a745', '#ffc107', '#dc3545'];
        return {
            label: type.charAt(0).toUpperCase() + type.slice(1),
            data: typeResults.map(r => ({ x: r.intensity * 100, y: r.confidence * 100 })),
            borderColor: colors[idx % colors.length],
            backgroundColor: colors[idx % colors.length] + '33',
            tension: 0.4
        };
    });

    new Chart(canvas2, {
        type: 'line',
        data: { datasets },
        options: {
            responsive: true,
            scales: {
                x: {
                    type: 'linear',
                    title: { display: true, text: 'Attack Intensity (%)' }
                },
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: { display: true, text: 'Detection Confidence (%)' }
                }
            }
        }
    });

    // Chart 3: Z-Score vs Intensity
    const chart3Div = document.createElement('div');
    chart3Div.className = 'chart-container';
    chart3Div.innerHTML = '<div class="chart-title">Z-Score vs Attack Intensity</div>';

    const canvas3 = document.createElement('canvas');
    chart3Div.appendChild(canvas3);
    container.appendChild(chart3Div);

    const zScoreDatasets = attackTypes.map((type, idx) => {
        const typeResults = results.filter(r => r.attack_type === type);
        const colors = ['#667eea', '#28a745', '#ffc107', '#dc3545'];
        return {
            label: type.charAt(0).toUpperCase() + type.slice(1),
            data: typeResults.map(r => ({ x: r.intensity * 100, y: r.z_score })),
            borderColor: colors[idx % colors.length],
            backgroundColor: colors[idx % colors.length] + '33',
            tension: 0.4
        };
    });

    new Chart(canvas3, {
        type: 'line',
        data: { datasets: zScoreDatasets },
        options: {
            responsive: true,
            scales: {
                x: {
                    type: 'linear',
                    title: { display: true, text: 'Attack Intensity (%)' }
                },
                y: {
                    title: { display: true, text: 'Z-Score' }
                }
            }
        }
    });
}

// ============================================================================
// COMPREHENSIVE ATTACK ANALYSIS CHARTS
// ============================================================================

function createAllAttackCharts(container, attack, details, data) {
    container.innerHTML = '';

    const mainGrid = document.createElement('div');
    mainGrid.style.cssText = 'display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;';
    container.appendChild(mainGrid);

    // 1. Attack Breakdown
    createDetailedAttackBreakdown(mainGrid, attack);

    // 2. Text Length Comparison
    createTextLengthComparison(mainGrid, data.original_text, data.attacked_text);

    // 3. Layer Survival Under Attack
    if (details.comparison_details) {
        createLayerSurvivalChart(mainGrid, details.comparison_details.layer_scores, attack.total_change_rate);
    }

    // 4. Detection Confidence Meter
    createConfidenceMeter(mainGrid, details.confidence, attack.total_change_rate);

    // 5. Attack Severity Gauge
    createAttackSeverityGauge(mainGrid, attack);

    // 6. Word-Level Changes Timeline
    createWordChangesTimeline(mainGrid, attack);

    // 7. Statistical Metrics
    if (details.statistical_analysis) {
        createStatisticalMetricsChart(mainGrid, details.statistical_analysis);
    }

    // 8. Ensemble Voting (if available)
    if (details.ensemble_confidence) {
        createEnsembleVotingResultChart(mainGrid, details.ensemble_confidence);
    }
}

function createDetailedAttackBreakdown(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">⚔️ Detailed Attack Breakdown</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Preserved', 'Deleted', 'Inserted', 'Substituted'],
            datasets: [{
                label: 'Word Count',
                data: [attack.unchanged, attack.deletions, attack.insertions, attack.substitutions],
                backgroundColor: ['#28a745', '#dc3545', '#ffc107', '#fd7e14'],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        afterLabel: function(context) {
                            const rates = [attack.preservation_rate, attack.deletion_rate, attack.insertion_rate, attack.substitution_rate];
                            return `${rates[context.dataIndex].toFixed(1)}% of original`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Number of Words' }
                }
            }
        }
    });
}

function createTextLengthComparison(container, originalText, attackedText) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">📏 Text Length Comparison</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const origWords = originalText.split(/\s+/).length;
    const origChars = originalText.length;
    const attackWords = attackedText.split(/\s+/).length;
    const attackChars = attackedText.length;

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Word Count', 'Character Count'],
            datasets: [{
                label: 'Original',
                data: [origWords, origChars],
                backgroundColor: '#667eea'
            }, {
                label: 'Attacked',
                data: [attackWords, attackChars],
                backgroundColor: '#dc3545'
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Count' }
                }
            }
        }
    });
}

function createLayerSurvivalChart(container, layerScores, attackIntensity) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🛡️ Layer Survival Under Attack</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const scores = Object.values(layerScores).map(v => v * 100);

    // Categorize by survival
    const survived = scores.filter(s => s >= 30).length;
    const damaged = scores.filter(s => s >= 15 && s < 30).length;
    const destroyed = scores.filter(s => s < 15).length;

    new Chart(canvas, {
        type: 'pie',
        data: {
            labels: [`Survived (${survived})`, `Damaged (${damaged})`, `Destroyed (${destroyed})`],
            datasets: [{
                data: [survived, damaged, destroyed],
                backgroundColor: ['#28a745', '#ffc107', '#dc3545'],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' },
                title: {
                    display: true,
                    text: `Against ${attackIntensity.toFixed(0)}% Attack Intensity`
                }
            }
        }
    });
}

function createConfidenceMeter(container, confidence, attackRate) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">📊 Detection Confidence Meter</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const cappedConfidence = Math.min(confidence * 100, 100);

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: ['Confidence', 'Uncertainty'],
            datasets: [{
                data: [cappedConfidence, 100 - cappedConfidence],
                backgroundColor: [
                    confidence >= 0.5 ? '#28a745' : confidence >= 0.3 ? '#ffc107' : '#dc3545',
                    '#e9ecef'
                ],
                borderWidth: 0,
                circumference: 180,
                rotation: 270
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            if (context.dataIndex === 0) {
                                return `Confidence: ${cappedConfidence.toFixed(1)}%`;
                            }
                            return '';
                        }
                    }
                }
            }
        }
    });
}

function createAttackSeverityGauge(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🔥 Attack Severity Level</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    const severityMap = {
        'low': 20,
        'medium': 40,
        'high': 60,
        'very_high': 80,
        'extreme': 100
    };

    const severityValue = severityMap[attack.severity] || 0;

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Low', 'Medium', 'High', 'Very High', 'Extreme'],
            datasets: [{
                label: 'Severity',
                data: [20, 40, 60, 80, 100],
                backgroundColor: function(context) {
                    const value = context.parsed.y;
                    if (value <= severityValue) {
                        return value <= 40 ? '#28a745' : value <= 60 ? '#ffc107' : value <= 80 ? '#fd7e14' : '#dc3545';
                    }
                    return '#e9ecef';
                }
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: `Current: ${attack.severity.toUpperCase().replace(/_/g, ' ')}`
                }
            },
            scales: {
                x: {
                    display: false
                }
            }
        }
    });
}

function createWordChangesTimeline(container, attack) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">📈 Word-Level Changes Distribution</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'line',
        data: {
            labels: ['Preserved', 'Deleted', 'Inserted', 'Substituted'],
            datasets: [{
                label: 'Percentage',
                data: [
                    attack.preservation_rate,
                    attack.deletion_rate,
                    attack.insertion_rate,
                    attack.substitution_rate
                ],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 6,
                pointBackgroundColor: ['#28a745', '#dc3545', '#ffc107', '#fd7e14']
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: { display: true, text: 'Percentage (%)' }
                }
            }
        }
    });
}

function createStatisticalMetricsChart(container, stats) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">📐 Statistical Metrics</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'radar',
        data: {
            labels: ['Z-Score (norm)', 'P-Value (inv)', 'Significance'],
            datasets: [{
                label: 'Statistical Strength',
                data: [
                    Math.min(stats.z_score / 4 * 100, 100), // Normalize to 0-100
                    Math.max((1 - stats.p_value) * 100, 0),  // Invert p-value
                    stats.significance === 'extremely_significant' ? 100 :
                    stats.significance === 'very_highly_significant' ? 90 :
                    stats.significance === 'highly_significant' ? 80 :
                    stats.significance === 'significant' ? 60 : 30
                ],
                backgroundColor: 'rgba(40, 167, 69, 0.2)',
                borderColor: '#28a745',
                borderWidth: 2,
                pointBackgroundColor: '#28a745'
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

function createEnsembleVotingResultChart(container, ensemble) {
    const chartDiv = document.createElement('div');
    chartDiv.className = 'chart-container';
    chartDiv.innerHTML = '<div class="chart-title">🗳️ Ensemble Voting Results</div>';

    const canvas = document.createElement('canvas');
    chartDiv.appendChild(canvas);
    container.appendChild(chartDiv);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: ['Passed', 'Failed', 'Total'],
            datasets: [{
                label: 'Layers',
                data: [
                    ensemble.passed_layers,
                    ensemble.total_layers - ensemble.passed_layers,
                    ensemble.total_layers
                ],
                backgroundColor: ['#28a745', '#dc3545', '#667eea']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        afterLabel: function(context) {
                            if (context.dataIndex === 0) {
                                return `${(ensemble.ensemble_score * 100).toFixed(1)}% pass rate`;
                            }
                            return '';
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Number of Layers' }
                }
            }
        }
    });
}

// ============================================================================
// BEFORE/AFTER COMPARISON HTML
// ============================================================================

function createBeforeAfterHTML(beforeAfter) {
    return `
        <div class="before-after-grid" style="margin-top: 30px;">
            <div class="comparison-card">
                <h4>📄 Original Text</h4>
                <div class="metric-row">
                    <span class="metric-label">Length</span>
                    <span class="metric-value">${beforeAfter.original.length}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Words</span>
                    <span class="metric-value">${beforeAfter.original.word_count}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Unique Words</span>
                    <span class="metric-value">${beforeAfter.original.unique_words}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Avg Word Length</span>
                    <span class="metric-value">${beforeAfter.original.avg_word_length}</span>
                </div>
            </div>

            <div class="comparison-card">
                <h4>🔄 Modified Text</h4>
                <div class="metric-row">
                    <span class="metric-label">Length</span>
                    <span class="metric-value">${beforeAfter.modified.length}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Words</span>
                    <span class="metric-value">${beforeAfter.modified.word_count}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Unique Words</span>
                    <span class="metric-value">${beforeAfter.modified.unique_words}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Avg Word Length</span>
                    <span class="metric-value">${beforeAfter.modified.avg_word_length}</span>
                </div>
            </div>

            <div class="comparison-card">
                <h4>📊 Changes</h4>
                <div class="metric-row">
                    <span class="metric-label">Length Change</span>
                    <span class="metric-value metric-change ${beforeAfter.changes.length_change >= 0 ? 'positive' : 'negative'}">
                        ${beforeAfter.changes.length_change >= 0 ? '+' : ''}${beforeAfter.changes.length_change} (${beforeAfter.changes.length_change_pct}%)
                    </span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Word Count Change</span>
                    <span class="metric-value metric-change ${beforeAfter.changes.word_count_change >= 0 ? 'positive' : 'negative'}">
                        ${beforeAfter.changes.word_count_change >= 0 ? '+' : ''}${beforeAfter.changes.word_count_change} (${beforeAfter.changes.word_count_change_pct}%)
                    </span>
                </div>
                <div class="metric-row">
                    <span class="metric-label">Unique Words Change</span>
                    <span class="metric-value metric-change ${beforeAfter.changes.unique_words_change >= 0 ? 'positive' : 'negative'}">
                        ${beforeAfter.changes.unique_words_change >= 0 ? '+' : ''}${beforeAfter.changes.unique_words_change}
                    </span>
                </div>
            </div>
        </div>
    `;
}