// Research Page JavaScript

// Global variables
let statsChart = null;

// Initialize research page
document.addEventListener('DOMContentLoaded', function() {
    initializeResearchPage();
    setupEventListeners();
    initializeStatsChart();
});

function initializeResearchPage() {
    console.log('Research page initialized');
    // Add animations to blood group cards
    animateBloodGroupCards();
}

function setupEventListeners() {
    // Search functionality
    const searchInput = document.getElementById('researchSearch');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            filterResearchContent(e.target.value);
        });
    }

    // Blood group card interactions
    const bloodGroupCards = document.querySelectorAll('.blood-group-card');
    bloodGroupCards.forEach(card => {
        card.addEventListener('click', function() {
            showBloodGroupDetails(this.dataset.group);
        });
    });

    // Region selector
    const regionSelect = document.getElementById('regionSelect');
    if (regionSelect) {
        regionSelect.addEventListener('change', function() {
            updateRegionStats(this.value);
        });
    }
}

function animateBloodGroupCards() {
    const cards = document.querySelectorAll('.blood-group-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

function filterResearchContent(searchTerm) {
    const term = searchTerm.toLowerCase();
    
    // Filter blood group cards
    const bloodGroupCards = document.querySelectorAll('.blood-group-card');
    bloodGroupCards.forEach(card => {
        const bloodType = card.querySelector('.blood-type').textContent.toLowerCase();
        const description = card.querySelector('.card-content p').textContent.toLowerCase();
        
        if (bloodType.includes(term) || description.includes(term)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });

    // Filter research papers
    const paperCards = document.querySelectorAll('.paper-card');
    paperCards.forEach(card => {
        const title = card.querySelector('h3').textContent.toLowerCase();
        const content = card.querySelector('p').textContent.toLowerCase();
        
        if (title.includes(term) || content.includes(term)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

function showBloodGroupDetails(bloodGroup) {
    // Create modal with detailed information
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>Blood Group ${bloodGroup} - Detailed Information</h3>
                <button class="modal-close" onclick="closeModal(this)">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="modal-body">
                ${getBloodGroupDetails(bloodGroup)}
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    modal.style.display = 'block';
    
    // Add event listener to close modal when clicking outside
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeModal(modal.querySelector('.modal-close'));
        }
    });
}

function getBloodGroupDetails(bloodGroup) {
    const details = {
        'A+': {
            antigens: 'A antigens, Rh factor positive',
            antibodies: 'Anti-B antibodies',
            donation: 'Can donate to A+, AB+',
            reception: 'Can receive from A+, A-, O+, O-',
            prevalence: '34% worldwide',
            characteristics: 'Common in European populations',
            diet: 'Recommended: vegetarian diet, low stress',
            personality: 'Organized, responsible, calm'
        },
        'A-': {
            antigens: 'A antigens, Rh factor negative',
            antibodies: 'Anti-B antibodies, Anti-Rh antibodies',
            donation: 'Can donate to A+, A-, AB+, AB-',
            reception: 'Can receive from A-, O-',
            prevalence: '6% worldwide',
            characteristics: 'Less common, valuable for plasma donation',
            diet: 'Recommended: organic foods, avoid stress',
            personality: 'Detail-oriented, creative, sensitive'
        },
        'B+': {
            antigens: 'B antigens, Rh factor positive',
            antibodies: 'Anti-A antibodies',
            donation: 'Can donate to B+, AB+',
            reception: 'Can receive from B+, B-, O+, O-',
            prevalence: '9% worldwide',
            characteristics: 'Common in Asian populations',
            diet: 'Recommended: balanced diet, moderate exercise',
            personality: 'Flexible, creative, independent'
        },
        'B-': {
            antigens: 'B antigens, Rh factor negative',
            antibodies: 'Anti-A antibodies, Anti-Rh antibodies',
            donation: 'Can donate to B+, B-, AB+, AB-',
            reception: 'Can receive from B-, O-',
            prevalence: '2% worldwide',
            characteristics: 'Rare, valuable for universal plasma donation',
            diet: 'Recommended: fresh foods, avoid processed foods',
            personality: 'Individualistic, adaptable, intuitive'
        },
        'AB+': {
            antigens: 'A and B antigens, Rh factor positive',
            antibodies: 'None',
            donation: 'Can donate to AB+ only',
            reception: 'Can receive from all blood types (Universal Recipient)',
            prevalence: '3% worldwide',
            characteristics: 'Universal plasma donor',
            diet: 'Recommended: varied diet, regular exercise',
            personality: 'Adaptable, diplomatic, rational'
        },
        'AB-': {
            antigens: 'A and B antigens, Rh factor negative',
            antibodies: 'Anti-Rh antibodies',
            donation: 'Can donate to AB+, AB-',
            reception: 'Can receive from all negative blood types',
            prevalence: '1% worldwide (Rarest)',
            characteristics: 'Very rare, valuable for plasma donation',
            diet: 'Recommended: organic diet, stress management',
            personality: 'Analytical, empathetic, complex'
        },
        'O+': {
            antigens: 'None, Rh factor positive',
            antibodies: 'Anti-A and Anti-B antibodies',
            donation: 'Can donate to all positive blood types',
            reception: 'Can receive from O+, O-',
            prevalence: '38% worldwide (Most Common)',
            characteristics: 'Universal red cell donor for positive types',
            diet: 'Recommended: high-protein diet, regular exercise',
            personality: 'Practical, organized, leadership qualities'
        },
        'O-': {
            antigens: 'None, Rh factor negative',
            antibodies: 'Anti-A, Anti-B, and Anti-Rh antibodies',
            donation: 'Can donate to all blood types (Universal Donor)',
            reception: 'Can receive from O- only',
            prevalence: '7% worldwide',
            characteristics: 'Universal red cell donor, emergency blood',
            diet: 'Recommended: simple diet, avoid processed foods',
            personality: 'Responsible, practical, caring'
        }
    };

    const info = details[bloodGroup] || {};
    
    return `
        <div class="blood-group-details">
            <div class="detail-section">
                <h4>Antigens & Antibodies</h4>
                <p><strong>Antigens:</strong> ${info.antigens || 'N/A'}</p>
                <p><strong>Antibodies:</strong> ${info.antibodies || 'N/A'}</p>
            </div>
            
            <div class="detail-section">
                <h4>Compatibility</h4>
                <p><strong>Can donate to:</strong> ${info.donation || 'N/A'}</p>
                <p><strong>Can receive from:</strong> ${info.reception || 'N/A'}</p>
            </div>
            
            <div class="detail-section">
                <h4>Statistics</h4>
                <p><strong>Prevalence:</strong> ${info.prevalence || 'N/A'}</p>
                <p><strong>Characteristics:</strong> ${info.characteristics || 'N/A'}</p>
            </div>
            
            <div class="detail-section">
                <h4>Lifestyle Recommendations</h4>
                <p><strong>Diet:</strong> ${info.diet || 'N/A'}</p>
                <p><strong>Personality traits:</strong> ${info.personality || 'N/A'}</p>
            </div>
        </div>
    `;
}

function closeModal(button) {
    const modal = button.closest('.modal');
    if (modal) {
        modal.remove();
    }
}

function initializeStatsChart() {
    const ctx = document.getElementById('statsChart');
    if (!ctx) return;

    const regionalData = {
        global: [34, 6, 9, 2, 3, 1, 38, 7],
        asia: [27, 5, 32, 8, 5, 2, 18, 3],
        europe: [42, 6, 10, 2, 4, 1, 30, 5],
        africa: [26, 8, 13, 4, 4, 1, 38, 6],
        americas: [40, 6, 11, 2, 4, 1, 29, 7]
    };

    statsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
            datasets: [{
                label: 'Blood Group Distribution (%)',
                data: regionalData.global,
                backgroundColor: [
                    '#FF6384',
                    '#36A2EB',
                    '#FFCE56',
                    '#4BC0C0',
                    '#9966FF',
                    '#FF9F40',
                    '#FF6384',
                    '#C9CBCF'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Percentage (%)'
                    }
                }
            }
        }
    });
}

function updateRegionStats(region) {
    if (!statsChart) return;

    const regionalData = {
        global: [34, 6, 9, 2, 3, 1, 38, 7],
        asia: [27, 5, 32, 8, 5, 2, 18, 3],
        europe: [42, 6, 10, 2, 4, 1, 30, 5],
        africa: [26, 8, 13, 4, 4, 1, 38, 6],
        americas: [40, 6, 11, 2, 4, 1, 29, 7]
    };

    statsChart.data.datasets[0].data = regionalData[region] || regionalData.global;
    statsChart.update();
}

// Blood compatibility checker
function checkCompatibility() {
    const donorType = document.getElementById('donorType').value;
    const recipientType = document.getElementById('recipientType').value;
    const resultDiv = document.getElementById('compatibilityResult');

    if (!donorType || !recipientType) {
        resultDiv.textContent = 'Please select both donor and recipient blood types';
        resultDiv.className = 'compatibility-result';
        return;
    }

    const compatibility = checkBloodCompatibility(donorType, recipientType);
    
    if (compatibility.compatible) {
        resultDiv.textContent = `Compatible! ${donorType} blood can be safely donated to ${recipientType} recipient.`;
        resultDiv.className = 'compatibility-result compatible';
    } else {
        resultDiv.textContent = `Not compatible! ${donorType} blood cannot be donated to ${recipientType} recipient.`;
        resultDiv.className = 'compatibility-result incompatible';
    }
}

function checkBloodCompatibility(donor, recipient) {
    // Simplified compatibility rules
    const rules = {
        'O-': { compatible: true }, // Universal donor
        'O+': { compatible: recipient.includes('+') },
        'A-': { compatible: ['A+', 'A-', 'AB+', 'AB-'].includes(recipient) },
        'A+': { compatible: ['A+', 'AB+'].includes(recipient) },
        'B-': { compatible: ['B+', 'B-', 'AB+', 'AB-'].includes(recipient) },
        'B+': { compatible: ['B+', 'AB+'].includes(recipient) },
        'AB-': { compatible: ['AB+', 'AB-'].includes(recipient) },
        'AB+': { compatible: recipient === 'AB+' } // Universal recipient
    };

    return rules[donor] || { compatible: false };
}

// Add CSS for modal
const modalStyles = `
    <style>
    .blood-group-details {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
    }
    
    .detail-section {
        padding: 15px;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
    }
    
    .detail-section h4 {
        color: #2d3748;
        margin-bottom: 10px;
        font-size: 1rem;
    }
    
    .detail-section p {
        color: #718096;
        font-size: 0.9rem;
        margin-bottom: 5px;
    }
    
    .detail-section strong {
        color: #4a5568;
    }
    
    @media (max-width: 768px) {
        .blood-group-details {
            grid-template-columns: 1fr;
        }
    }
    </style>
`;

document.head.insertAdjacentHTML('beforeend', modalStyles);

// Add global function for compatibility checker
window.checkCompatibility = checkCompatibility;
