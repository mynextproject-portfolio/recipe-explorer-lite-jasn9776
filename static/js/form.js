// Dynamic form fields for ingredients and instructions (with drag-and-drop)

var MAX_INGREDIENTS = 20;

// Ingredients functionality
function addIngredient() {
    const container = document.getElementById('ingredients-container');
    var currentCount = container.children.length;
    if (currentCount >= MAX_INGREDIENTS) {
        alert("Maximum " + MAX_INGREDIENTS + " ingredients allowed");
        return;
    }

    const ingredientDiv = document.createElement('div');
    ingredientDiv.className = 'ingredient-item mb-2';
    ingredientDiv.innerHTML = `
        <div class="input-group">
            <input type="text" class="form-control ingredient-input" placeholder="Enter ingredient..." required>
            <button type="button" class="btn btn-outline-danger remove-ingredient">Remove</button>
        </div>
    `;
    container.appendChild(ingredientDiv);
}

function removeIngredient(button) {
    const ingredientItem = button.closest('.ingredient-item');
    const container = document.getElementById('ingredients-container');
    if (container.children.length > 1) {
        ingredientItem.remove();
    }
}

// Instruction steps (drag-and-drop)
function createInstructionElement(value = '') {
    const div = document.createElement('div');
    div.className = 'list-group-item instruction-item d-flex align-items-start';
    div.setAttribute('draggable', 'true');
    div.innerHTML = `
        <div class="me-2 drag-handle" style="cursor:grab;">☰</div>
        <textarea class="form-control instruction-input me-2" rows="2" placeholder="Enter instruction step...">${value}</textarea>
        <button type="button" class="btn btn-outline-danger remove-instruction">Remove</button>
    `;
    return div;
}

function hookInstructionButtons() {
    const container = document.getElementById('instructions-container');
    const addBtn = document.getElementById('add-instruction');
    if (!container) return;

    addBtn && addBtn.addEventListener('click', function() {
        container.appendChild(createInstructionElement(''));
    });

    container.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-instruction')) {
            const item = e.target.closest('.instruction-item');
            if (container.querySelectorAll('.instruction-item').length > 1) {
                item.remove();
            }
        }
    });
}

function enableInstructionDnD() {
    const container = document.getElementById('instructions-container');
    if (!container) return;

    let dragging = null;

    container.addEventListener('dragstart', function(e) {
        const item = e.target.closest('.instruction-item');
        if (!item) return;
        dragging = item;
        item.classList.add('dragging');
        try { e.dataTransfer.setData('text/plain', 'drag'); } catch (err) {}
    });

    container.addEventListener('dragend', function(e) {
        if (dragging) dragging.classList.remove('dragging');
        dragging = null;
    });

    container.addEventListener('dragover', function(e) {
        e.preventDefault();
        const after = getDragAfterElement(container, e.clientY);
        if (!dragging) return;
        if (after == null) {
            container.appendChild(dragging);
        } else {
            container.insertBefore(dragging, after);
        }
    });

    function getDragAfterElement(container, y) {
        const draggableElements = [...container.querySelectorAll('.instruction-item:not(.dragging)')];
        let closest = { offset: Number.NEGATIVE_INFINITY, element: null };
        for (const child of draggableElements) {
            const box = child.getBoundingClientRect();
            const offset = y - box.top - box.height / 2;
            if (offset < 0 && offset > closest.offset) {
                closest = { offset: offset, element: child };
            }
        }
        return closest.element;
    }
}

// Form submission: collect ingredients and instructions
document.addEventListener('DOMContentLoaded', function() {
    // Wire ingredients add/remove
    const ingredientsContainer = document.getElementById('ingredients-container');
    const addIngredientBtn = document.getElementById('add-ingredient');
    if (addIngredientBtn) addIngredientBtn.addEventListener('click', addIngredient);
    if (ingredientsContainer) {
        ingredientsContainer.addEventListener('click', function(e) {
            if (e.target.classList.contains('remove-ingredient')) removeIngredient(e.target);
        });
    }

    // Instructions
    hookInstructionButtons();
    enableInstructionDnD();

    // Form submit handler
    const theForm = document.querySelector('form');
    if (theForm) {
        theForm.addEventListener('submit', function(e) {
            // gather ingredients
            const ingredients = [];
            document.querySelectorAll('.ingredient-input').forEach(input => {
                if (input.value.trim()) ingredients.push(input.value.trim());
            });
            const ingField = document.getElementById('ingredients-data');
            if (ingField) ingField.value = ingredients.join('\n');

            // gather instruction steps and set JSON
            const steps = [];
            document.querySelectorAll('.instruction-input').forEach(input => {
                if (input.value.trim()) steps.push(input.value.trim());
            });
            const instrField = document.getElementById('instructions-data');
            if (instrField) instrField.value = JSON.stringify(steps);
        });
    }

    // Existing remove buttons for ingredients
    updateIngredientRemoveListeners = function() {};
});
