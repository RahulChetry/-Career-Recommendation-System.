// Client-side interactions and API fetch logic for AuraCareer

document.addEventListener("DOMContentLoaded", () => {
    // 1. Tab Switching Logic
    const navButtons = document.querySelectorAll(".nav-btn");
    const tabs = document.querySelectorAll(".tab-content");

    navButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            const targetTab = btn.getAttribute("data-tab");
            
            navButtons.forEach(b => b.classList.remove("active"));
            tabs.forEach(t => t.classList.remove("active"));
            
            btn.classList.add("active");
            document.getElementById(targetTab).classList.add("active");
            
            // If ML Analytics tab is opened, fetch model data and draw charts
            if (targetTab === "analytics-tab") {
                fetchAnalyticsAndDraw();
            }
        });
    });

    // Dashboard Hero Buttons to switch tabs
    document.querySelector(".start-assessment-trigger").addEventListener("click", () => {
        document.querySelector('[data-tab="assessment-tab"]').click();
    });
    
    document.querySelector(".start-class10-trigger").addEventListener("click", () => {
        document.querySelector('[data-tab="class10-tab"]').click();
    });

    // 2. Slider Value Syncing
    const sliders = [
        { id: "logical_thinking", valId: "val-logical", suffix: "" },
        { id: "coding_skills", valId: "val-coding", suffix: "" },
        { id: "communication_skills", valId: "val-comm", suffix: "" },
        { id: "creativity", valId: "val-creativity", suffix: "" },
        { id: "mathematics", valId: "val-math", suffix: "" },
        { id: "design_skills", valId: "val-design", suffix: "" },
        { id: "writing_skills", valId: "val-writing", suffix: "" },
        { id: "science_interest", valId: "val-science", suffix: "" },
        { id: "business_interest", valId: "val-business", suffix: "" },
        { id: "academic_score", valId: "val-academic", suffix: "%" }
    ];

    sliders.forEach(sliderInfo => {
        const input = document.getElementById(sliderInfo.id);
        const output = document.getElementById(sliderInfo.valId);
        
        if (input && output) {
            input.addEventListener("input", (e) => {
                output.textContent = e.target.value + sliderInfo.suffix;
            });
        }
    });

    // 3. College Career Quiz Form Submission
    const assessmentForm = document.getElementById("assessment-form");
    const quizLoader = document.getElementById("quiz-loader");
    const careerOutput = document.getElementById("career-output");

    assessmentForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        // Show loader, hide previous result
        quizLoader.classList.remove("hidden");
        careerOutput.classList.add("hidden");
        
        // Build payload
        const formData = new FormData(assessmentForm);
        const payload = {};
        formData.forEach((value, key) => {
            payload[key] = value;
        });

        try {
            const response = await fetch("/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Populate result details
                document.getElementById("career-title").textContent = data.career;
                document.getElementById("career-dept").textContent = `Department: ${data.department}`;
                document.getElementById("career-desc").textContent = data.description;
                document.getElementById("career-match").textContent = `${data.match_percentage}%`;
                document.getElementById("model-tag").textContent = data.model_used;
                
                // Populate Skills
                const skillsList = document.getElementById("skills-list");
                skillsList.innerHTML = "";
                data.skills_required.forEach(skill => {
                    const li = document.createElement("li");
                    li.textContent = skill;
                    skillsList.appendChild(li);
                });
                
                // Populate Certifications
                const certsList = document.getElementById("certs-list");
                certsList.innerHTML = "";
                data.certifications.forEach(cert => {
                    const li = document.createElement("li");
                    li.textContent = cert;
                    certsList.appendChild(li);
                });
                
                // Populate Roadmap Timeline
                const timeline = document.getElementById("roadmap-timeline");
                timeline.innerHTML = "";
                data.roadmap.forEach((step, index) => {
                    const stepDiv = document.createElement("div");
                    stepDiv.className = "timeline-step";
                    stepDiv.innerHTML = `
                        <div class="timeline-marker">${index + 1}</div>
                        <div class="timeline-content">
                            <h4>${step.step}</h4>
                            <p>${step.desc}</p>
                        </div>
                    `;
                    timeline.appendChild(stepDiv);
                });
                
                // Populate Recommended Courses
                const coursesContainer = document.getElementById("courses-container");
                coursesContainer.innerHTML = "";
                data.courses.forEach(course => {
                    const courseDiv = document.createElement("div");
                    courseDiv.className = "course-item";
                    courseDiv.innerHTML = `
                        <div class="course-info">
                            <h4>${course.name}</h4>
                            <p>Premium resources to master the skills needed for this field.</p>
                        </div>
                        <a href="${course.url}" target="_blank" class="course-link">
                            Go to Course <i class="fa-solid fa-arrow-up-right-from-square"></i>
                        </a>
                    `;
                    coursesContainer.appendChild(courseDiv);
                });

                // Populate Alternative Recommendations
                const altContainer = document.getElementById("alt-container");
                altContainer.innerHTML = "";
                data.alternatives.forEach(alt => {
                    const altDiv = document.createElement("div");
                    altDiv.className = "alt-item";
                    altDiv.innerHTML = `
                        <div>
                            <div class="alt-title">${alt.career}</div>
                            <div class="alt-dept">${alt.department}</div>
                        </div>
                        <div class="alt-match">${alt.match_percentage}% Match</div>
                    `;
                    altContainer.appendChild(altDiv);
                });

                // Hide loader, show result output
                quizLoader.classList.add("hidden");
                careerOutput.classList.remove("hidden");
                
                // Smooth scroll to results
                careerOutput.scrollIntoView({ behavior: "smooth" });
                
            } else {
                alert(`Error: ${data.error}`);
                quizLoader.classList.add("hidden");
            }
        } catch (err) {
            console.error(err);
            alert("Network error occurred while fetching predictions.");
            quizLoader.classList.add("hidden");
        }
    });

    // 4. Class 10 Stream Counselor Form Submission
    const class10Form = document.getElementById("class10-form");
    const counselorLoader = document.getElementById("counselor-loader");
    const streamOutput = document.getElementById("stream-output");
    let streamChartInstance = null; // store to destroy and recreate

    class10Form.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        counselorLoader.classList.remove("hidden");
        streamOutput.classList.add("hidden");
        
        // Build ratings values
        const scores = {};
        const subjectDivs = document.querySelectorAll(".rating-stars");
        subjectDivs.forEach(div => {
            const subject = div.getAttribute("data-subject");
            const checkedRadio = div.querySelector('input:checked');
            scores[subject] = checkedRadio ? parseInt(checkedRadio.value) : 3;
        });
        
        // Build interests lists
        const interests = [];
        document.querySelectorAll('input[name="interest"]:checked').forEach(cb => {
            interests.push(cb.value);
        });
        
        // Build hobbies lists
        const hobbies = [];
        document.querySelectorAll('input[name="hobby"]:checked').forEach(cb => {
            hobbies.push(cb.value);
        });
        
        const payload = { scores, interests, hobbies };

        try {
            const response = await fetch("/predict_stream", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Populate stream details
                document.getElementById("stream-title").textContent = data.recommended_stream;
                document.getElementById("stream-desc").textContent = data.description;
                document.getElementById("stream-match").textContent = `${data.match_percentage}%`;
                document.getElementById("stream-curriculum").textContent = data.curriculum;
                document.getElementById("stream-steps").textContent = data.next_steps;
                
                // Populate Prominent Careers list
                const streamCareersGrid = document.getElementById("stream-careers");
                streamCareersGrid.innerHTML = "";
                
                // Map appropriate icons for careers
                const careerIcons = {
                    "Software Engineer": "fa-code",
                    "Data Scientist": "fa-chart-pie",
                    "UI/UX Designer": "fa-palette",
                    "Graphic Designer": "fa-compass-drafting",
                    "Content Writer": "fa-pen-fancy",
                    "Digital Marketer": "fa-bullhorn",
                    "Financial Analyst": "fa-arrow-trend-up",
                    "Investment Banker": "fa-vault",
                    "HR Manager": "fa-users-gear",
                    "Healthcare Analyst": "fa-heart-pulse",
                    "Bioinformatician": "fa-dna",
                    "Clinical Researcher": "fa-microscope",
                    "Animator": "fa-film"
                };

                data.career_options.forEach(career => {
                    const iconClass = careerIcons[career] || "fa-briefcase";
                    const item = document.createElement("div");
                    item.className = "stream-career-item";
                    item.innerHTML = `
                        <i class="fa-solid ${iconClass}"></i>
                        <h4>${career}</h4>
                    `;
                    streamCareersGrid.appendChild(item);
                });
                
                // Render stream chart distribution
                const ctx = document.getElementById("streamChart").getContext("2d");
                if (streamChartInstance) {
                    streamChartInstance.destroy();
                }
                
                const chartLabels = Object.keys(data.all_streams_matches);
                const chartValues = Object.values(data.all_streams_matches);
                
                streamChartInstance = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: chartLabels,
                        datasets: [{
                            data: chartValues,
                            backgroundColor: [
                                '#6366f1', // PCM - purple
                                '#10b981', // PCB - green
                                '#0ea5e9', // Commerce - blue
                                '#d946ef'  // Arts - pink
                            ],
                            borderWidth: 1,
                            borderColor: 'rgba(255,255,255,0.08)'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                labels: {
                                    color: '#9a99a8',
                                    font: { family: 'Outfit', size: 12 }
                                }
                            }
                        }
                    }
                });

                counselorLoader.classList.add("hidden");
                streamOutput.classList.remove("hidden");
                streamOutput.scrollIntoView({ behavior: "smooth" });
                
            } else {
                alert(`Error: ${data.error}`);
                counselorLoader.classList.add("hidden");
            }
        } catch (err) {
            console.error(err);
            alert("Network error occurred while fetching counseling stream recommendations.");
            counselorLoader.classList.add("hidden");
        }
    });

    // 5. ML Analytics Charts Loading
    let accuracyChartInstance = null;
    let featuresChartInstance = null;

    async function fetchAnalyticsAndDraw() {
        try {
            const response = await fetch("/model_info");
            const data = await response.json();
            
            // Check if accuracyChart exists already
            const accCtx = document.getElementById("accuracyChart").getContext("2d");
            if (accuracyChartInstance) {
                accuracyChartInstance.destroy();
            }
            
            const models = Object.keys(data.model_accuracies);
            const accuracies = Object.values(data.model_accuracies);
            
            accuracyChartInstance = new Chart(accCtx, {
                type: 'bar',
                data: {
                    labels: models,
                    datasets: [{
                        label: 'Accuracy Score (%)',
                        data: accuracies,
                        backgroundColor: [
                            'rgba(99, 102, 241, 0.7)',  // Random Forest - purple
                            'rgba(14, 165, 233, 0.7)',  // Decision Tree - blue
                            'rgba(217, 70, 239, 0.7)'   // KNN - pink
                        ],
                        borderColor: [
                            '#6366f1',
                            '#0ea5e9',
                            '#d946ef'
                        ],
                        borderWidth: 1.5
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            min: 50,
                            max: 100,
                            grid: { color: 'rgba(255,255,255,0.05)' },
                            ticks: { color: '#9a99a8', font: { family: 'Inter' } }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: '#9a99a8', font: { family: 'Outfit', size: 13 } }
                        }
                    },
                    plugins: {
                        legend: { display: false }
                    }
                }
            });
            
            // Features importance horizontal bar chart
            const featCtx = document.getElementById("featuresChart").getContext("2d");
            if (featuresChartInstance) {
                featuresChartInstance.destroy();
            }
            
            const featureNames = Object.keys(data.feature_importances);
            const importances = Object.values(data.feature_importances);
            
            // Clean up feature names for pretty printing (replace underscore with space)
            const cleanFeatureNames = featureNames.map(f => f.replace("_", " "));

            featuresChartInstance = new Chart(featCtx, {
                type: 'bar',
                data: {
                    labels: cleanFeatureNames,
                    datasets: [{
                        label: 'Importance Weight (%)',
                        data: importances,
                        backgroundColor: 'rgba(14, 165, 233, 0.65)',
                        borderColor: '#0ea5e9',
                        borderWidth: 1.5
                    }]
                },
                options: {
                    indexAxis: 'y', // horizontal bar chart
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: {
                            grid: { color: 'rgba(255,255,255,0.05)' },
                            ticks: { color: '#9a99a8', font: { family: 'Inter' } }
                        },
                        y: {
                            grid: { display: false },
                            ticks: { color: '#9a99a8', font: { family: 'Outfit', size: 12 } }
                        }
                    },
                    plugins: {
                        legend: { display: false }
                    }
                }
            });
            
        } catch (err) {
            console.error("Failed to load analytics details: ", err);
        }
    }
});
