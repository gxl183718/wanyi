function showAddCaseModal() {
    document.getElementById('modalTitle').textContent = '添加案例';
    document.getElementById('caseForm').action = '/admin/cases/add';
    document.getElementById('caseTitle').value = '';
    document.getElementById('caseDescription').value = '';
    document.getElementById('caseImage').value = '';
    document.getElementById('caseId').value = '';
    document.getElementById('caseModal').classList.add('show');
}

function showEditCaseModal(id, title, description) {
    document.getElementById('modalTitle').textContent = '编辑案例';
    document.getElementById('caseForm').action = '/admin/cases/edit/' + id;
    document.getElementById('caseTitle').value = title;
    document.getElementById('caseDescription').value = description;
    document.getElementById('caseImage').value = '';
    document.getElementById('caseId').value = id;
    document.getElementById('caseModal').classList.add('show');
}

function closeCaseModal() {
    document.getElementById('caseModal').classList.remove('show');
}

function showAddCraftModal() {
    document.getElementById('modalTitle').textContent = '添加工艺品';
    document.getElementById('craftForm').action = '/admin/crafts/add';
    document.getElementById('craftName').value = '';
    document.getElementById('craftPrice').value = '';
    document.getElementById('craftDescription').value = '';
    document.getElementById('craftImage').value = '';
    document.getElementById('craftId').value = '';
    document.getElementById('craftModal').classList.add('show');
}

function showEditCraftModal(id, name, price, description) {
    document.getElementById('modalTitle').textContent = '编辑工艺品';
    document.getElementById('craftForm').action = '/admin/crafts/edit/' + id;
    document.getElementById('craftName').value = name;
    document.getElementById('craftPrice').value = price;
    document.getElementById('craftDescription').value = description;
    document.getElementById('craftImage').value = '';
    document.getElementById('craftId').value = id;
    document.getElementById('craftModal').classList.add('show');
}

function closeCraftModal() {
    document.getElementById('craftModal').classList.remove('show');
}

window.onclick = function(event) {
    const caseModal = document.getElementById('caseModal');
    const craftModal = document.getElementById('craftModal');
    
    if (event.target === caseModal) {
        closeCaseModal();
    }
    if (event.target === craftModal) {
        closeCraftModal();
    }
}

document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeCaseModal();
        closeCraftModal();
    }
});
