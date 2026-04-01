const API_URL = "http://127.0.0.1:8000";

// Array mocked global
let db_reports = [];

document.getElementById("btn-simulate").addEventListener("click", async () => {
    const jsonStr = document.getElementById("mock-diff").value;
    const loading = document.getElementById("loading");
    
    try {
        const payload = JSON.parse(jsonStr);
        
        loading.classList.remove("hidden");
        // Simular um atraso na rede ao invés de bater no backend caso ele nao esteja on
        await new Promise(resolve => setTimeout(resolve, 1500));
        
        const isCritical = payload.changed_files.some(f => f.filename.includes('payment'));
        
        const mockedReport = {
            repository: payload.repository_name,
            branch: payload.branch_name,
            author: payload.author,
            score: isCritical ? 35 : 85,
            status: isCritical ? "blocked" : "approved",
            reasoning: isCritical 
                ? "Foi detectada uma alteração em módulo crítico (payment). A validação de CVV removida compromete seriamente a segurança dos fluxos de pagamento. Favor revisar imediatamente!"
                : "Parece muito bom! O código segue o padrão.",
            feedback: isCritical ? [
                {
                    filename: payload.changed_files[0].filename,
                    line: 16,
                    issue_description: "Remoção de barreira de validação no código de checkout",
                    suggestion: "Não remova a checagem de CVV."
                }
            ] : []
        };
        
        db_reports.unshift(mockedReport); // adiciona no topo
        
        // Atualiza UI
        renderReports(db_reports);
    } catch (err) {
        alert("JSON inválido!");
        console.error(err);
    } finally {
        loading.classList.add("hidden");
    }
});

async function fetchReports() {
    renderReports(db_reports);
}

function renderReports(reports) {
    const container = document.getElementById("reports-container");
    container.innerHTML = ""; // limpa

    if(reports.length === 0) {
        container.innerHTML = `<p class="empty-state">Nenhum MR analisado ainda.</p>`;
        return;
    }

    reports.forEach(report => {
        const isApproved = report.score >= 50;
        const scoreClass = isApproved ? 'score-good' : 'score-bad';

        const fbHtml = report.feedback.map(f => `
            <div class="feedback-item">
                <span class="file-line">${f.filename} ${f.line ? `(:${f.line})` : ''}</span>
                <span class="issue">${f.issue_description}</span>
                <span class="suggestion">💡 Sugestão: ${f.suggestion}</span>
            </div>
        `).join("");

        const html = `
        <div class="mr-card">
            <div class="card-header">
                <div class="branch-info">
                    <strong>${report.branch}</strong>
                    <span>por @${report.author}</span>
                    <span style="display:block; font-size:0.8rem; color:#94a3b8; margin-top:4px">Repositorio: ${report.repository}</span>
                </div>
                <div class="score-badge ${scoreClass}">
                    ${report.score}/100 
                </div>
            </div>
            <p class="reasoning">${report.reasoning}</p>
            ${report.feedback.length > 0 ? `<div class="feedback-list">${fbHtml}</div>` : ''}
        </div>
        `;
        container.insertAdjacentHTML('beforeend', html);
    });
}

// Inicializar lista
fetchReports();
