const apiUrl = "https://uf4vuhw6d6.execute-api.ap-northeast-1.amazonaws.com/status";

async function loadBatchResults() {
    const resultBody = document.getElementById("resultBody");
    resultBody.innerHTML = "";

    try {
        const response = await fetch(apiUrl);
        const data = await response.json();

        data.forEach(item => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${item.batch_name}</td>
                <td class="${item.status === "SUCCESS" ? "success" : "failed"}">${item.status}</td>
                <td>${item.duration_ms}</td>
                <td>${item.executed_at}</td>
                <td>${item.message}</td>
            `;

            resultBody.appendChild(row);
        });
    } catch (error) {
        const row = document.createElement("tr");
        row.innerHTML = `<td colspan="5">データの取得に失敗しました</td>`;
        resultBody.appendChild(row);
        console.error(error);
    }
}

document.getElementById("reloadButton").addEventListener("click", loadBatchResults);

loadBatchResults();