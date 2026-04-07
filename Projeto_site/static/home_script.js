async function addPerson() {
    const data = {
        name: document.getElementById('name').value,
    };

    const response = await fetch('/pessoas', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    });

    if (response.ok) {
        const result = await response.json();
        alert("Usuário " + result.name + " criado!");
    } else {
        alert("Erro ao enviar!");
    }
}