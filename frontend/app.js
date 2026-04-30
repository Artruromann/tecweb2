const API_URL = `${window.location.origin}/students`;
const AUTH_URL = `${window.location.origin}/auth`;
let pendingUsername = '';

document.addEventListener('DOMContentLoaded', () => {
    setupAuth();
    setupForm();
    restoreSession();
});

function setupAuth() {
    const authForm = document.getElementById('auth-form');
    const registerBtn = document.getElementById('register-btn');
    const logoutBtn = document.getElementById('logout-btn');
    const codeForm = document.getElementById('code-form');
    const backLoginBtn = document.getElementById('back-login-btn');

    authForm.addEventListener('submit', (e) => {
        e.preventDefault();
        authenticate('login');
    });

    registerBtn.addEventListener('click', () => {
        authenticate('register');
    });

    logoutBtn.addEventListener('click', logout);

    codeForm.addEventListener('submit', (e) => {
        e.preventDefault();
        verifyCode();
    });

    backLoginBtn.addEventListener('click', showLoginForm);
}

function restoreSession() {
    const token = localStorage.getItem('authToken');
    const username = localStorage.getItem('username');

    if (!token || !username) {
        showAuth();
        return;
    }

    showApp(username);
    loadStudents();
}

function authenticate(action) {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const email = document.getElementById('email').value.trim();
    const payload = action === 'register'
        ? { username, password, email }
        : { username, password };

    fetch(`${AUTH_URL}/${action}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => {
                throw new Error(err.detail || 'No se pudo iniciar sesion');
            });
        }
        return response.json();
    })
    .then(data => {
        if (action === 'register') {
            finishLogin(data);
            showMessage('Usuario creado', 'success');
            return;
        }

        pendingUsername = username;
        showCodeForm();
        showMessage(data.dev_code ? `${data.message} Codigo: ${data.dev_code}` : data.message, 'success');
    })
    .catch(error => {
        showMessage('Error: ' + error.message, 'error');
    });
}

function verifyCode() {
    const code = document.getElementById('login-code').value.trim();

    fetch(`${AUTH_URL}/verify-code`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ username: pendingUsername, code })
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => {
                throw new Error(err.detail || 'Codigo invalido');
            });
        }
        return response.json();
    })
    .then(data => {
        finishLogin(data);
        showMessage('Sesion iniciada', 'success');
    })
    .catch(error => {
        showMessage('Error: ' + error.message, 'error');
    });
}

function finishLogin(data) {
    localStorage.setItem('authToken', data.token);
    localStorage.setItem('username', data.user.username);
    document.getElementById('auth-form').reset();
    document.getElementById('code-form').reset();
    pendingUsername = '';
    showLoginForm();
    showApp(data.user.username);
    loadStudents();
}

function authHeaders() {
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('authToken')}`
    };
}

function showAuth() {
    document.getElementById('auth-section').style.display = 'block';
    document.getElementById('app-section').style.display = 'none';
}

function showCodeForm() {
    document.getElementById('auth-form').style.display = 'none';
    document.getElementById('code-form').style.display = 'block';
}

function showLoginForm() {
    document.getElementById('auth-form').style.display = 'block';
    document.getElementById('code-form').style.display = 'none';
}

function showApp(username) {
    document.getElementById('auth-section').style.display = 'none';
    document.getElementById('app-section').style.display = 'block';
    document.getElementById('current-user').textContent = `Usuario: ${username}`;
}

function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('username');
    pendingUsername = '';
    resetForm();
    showLoginForm();
    showAuth();
}

function handleUnauthorized() {
    logout();
    throw new Error('Tu sesion expiro. Inicia sesion nuevamente');
}

function loadStudents() {
    fetch(`${API_URL}/`, {
        headers: authHeaders()
    })
        .then(response => {
            if (response.status === 401 || response.status === 403) {
                return handleUnauthorized();
            }
            if (!response.ok) {
                throw new Error('Error al cargar estudiantes');
            }
            return response.json();
        })
        .then(students => {
            renderStudents(students);
        })
        .catch(error => {
            showMessage('Error al cargar estudiantes: ' + error.message, 'error');
        });
}

function renderStudents(students) {
    const tbody = document.getElementById('students-list');
    tbody.innerHTML = '';

    if (students.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">No hay estudiantes</td></tr>';
        return;
    }

    students.forEach(student => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${student.id}</td>
            <td>${student.name}</td>
            <td>${student.age}</td>
            <td>${student.grade}</td>
            <td>
                <button class="action-btn btn-edit" onclick="editStudent(${student.id}, '${student.name}', ${student.age}, ${student.grade})">Editar</button>
                <button class="action-btn btn-delete" onclick="deleteStudent(${student.id})">Eliminar</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function setupForm() {
    const form = document.getElementById('student-form');
    const cancelBtn = document.getElementById('cancel-btn');

    form.addEventListener('submit', (e) => {
        e.preventDefault();
        saveStudent();
    });

    cancelBtn.addEventListener('click', resetForm);
}

function saveStudent() {
    const id = document.getElementById('student-id').value;
    const name = document.getElementById('name').value;
    const age = parseInt(document.getElementById('age').value);
    const grade = parseFloat(document.getElementById('grade').value);

    const studentData = { name, age, grade };

    const method = id ? 'PUT' : 'POST';
    const url = id ? `${API_URL}/${id}` : `${API_URL}/`;

    fetch(url, {
        method: method,
        headers: authHeaders(),
        body: JSON.stringify(studentData)
    })
    .then(response => {
        if (response.status === 401 || response.status === 403) {
            return handleUnauthorized();
        }
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.detail || 'Error en la operacion'); });
        }
        return response.json();
    })
    .then(() => {
        showMessage(id ? 'Estudiante actualizado' : 'Estudiante creado', 'success');
        resetForm();
        loadStudents();
    })
    .catch(error => {
        showMessage('Error: ' + error.message, 'error');
    });
}

function editStudent(id, name, age, grade) {
    document.getElementById('student-id').value = id;
    document.getElementById('name').value = name;
    document.getElementById('age').value = age;
    document.getElementById('grade').value = grade;
    document.getElementById('form-title').textContent = 'Editar Estudiante';
    document.getElementById('submit-btn').textContent = 'Actualizar';
    document.getElementById('cancel-btn').style.display = 'inline-block';
}

function deleteStudent(id) {
    if (!confirm('Estas seguro de eliminar este estudiante?')) {
        return;
    }

    fetch(`${API_URL}/${id}`, {
        method: 'DELETE',
        headers: authHeaders()
    })
    .then(response => {
        if (response.status === 401 || response.status === 403) {
            return handleUnauthorized();
        }
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.detail || 'Error al eliminar'); });
        }
        return response.json();
    })
    .then(() => {
        showMessage('Estudiante eliminado', 'success');
        loadStudents();
    })
    .catch(error => {
        showMessage('Error: ' + error.message, 'error');
    });
}

function resetForm() {
    document.getElementById('student-form').reset();
    document.getElementById('student-id').value = '';
    document.getElementById('form-title').textContent = 'Nuevo Estudiante';
    document.getElementById('submit-btn').textContent = 'Guardar';
    document.getElementById('cancel-btn').style.display = 'none';
}

function showMessage(text, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.textContent = text;
    
    const container = document.querySelector('.container');
    container.insertBefore(messageDiv, container.firstChild);
    
    setTimeout(() => {
        messageDiv.remove();
    }, 3000);
}
