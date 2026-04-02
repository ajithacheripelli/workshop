class Calculator {
    constructor(historyElement, currentElement) {
        this.historyElement = historyElement;
        this.currentElement = currentElement;
        this.clear();
    }

    clear() {
        this.currentOperand = '0';
        this.previousOperand = '';
        this.operation = undefined;
        this.shouldResetScreen = false;
    }

    delete() {
        if (this.currentOperand === 'Error') {
            this.clear();
            return;
        }
        this.currentOperand = this.currentOperand.toString().slice(0, -1);
        if (this.currentOperand === '' || this.currentOperand === '-') {
            this.currentOperand = '0';
        }
    }

    appendNumber(number) {
        if (this.currentOperand === 'Error') this.clear();
        if (this.shouldResetScreen) {
            this.currentOperand = '';
            this.shouldResetScreen = false;
        }
        // Limit digit length to keep inside display
        if (this.currentOperand.length > 15) return;
        
        if (number === '.' && this.currentOperand.includes('.')) return;
        if (this.currentOperand === '0' && number !== '.') {
            this.currentOperand = number;
        } else {
            this.currentOperand += number;
        }
    }

    chooseOperation(operation) {
        if (this.currentOperand === 'Error') return;
        
        // Handles scientific operations immediately
        if (['sin', 'cos', 'tan', 'log', 'sqrt'].includes(operation)) {
            this.computeScientific(operation);
            return;
        }
        if (operation === 'pi') {
             this.currentOperand = Math.PI.toString();
             return;
        }
        if (operation === 'e') {
            this.currentOperand = Math.E.toString();
            return;
        }

        if (this.currentOperand === '' && operation !== '-' && this.previousOperand === '') return;
        
        // Allow starting with negative number
        if (this.currentOperand === '0' && operation === 'subtract') {
            this.currentOperand = '-';
            return;
        }

        if (this.previousOperand !== '') {
            this.compute();
        }
        this.operation = operation;
        this.previousOperand = this.currentOperand;
        this.currentOperand = '';
    }
    
    computeScientific(operation) {
        let compute;
        const current = parseFloat(this.currentOperand);
        if (isNaN(current)) return;
        switch (operation) {
            case 'sin':
                compute = Math.sin(current * Math.PI / 180);
                break;
            case 'cos':
                compute = Math.cos(current * Math.PI / 180);
                break;
            case 'tan':
                compute = Math.tan(current * Math.PI / 180);
                break;
            case 'log':
                if (current <= 0) { compute = 'Error'; } else { compute = Math.log10(current); }
                break;
            case 'sqrt':
                if (current < 0) { compute = 'Error'; } else { compute = Math.sqrt(current); }
                break;
            default:
                return;
        }
        this.currentOperand = compute.toString();
        
        if (this.currentOperand !== 'Error') {
             this.currentOperand = parseFloat(Number(compute).toFixed(10)).toString();
        }
        this.shouldResetScreen = true;
    }

    compute() {
        if (this.currentOperand === 'Error') return;
        let computation;
        const prev = parseFloat(this.previousOperand);
        const current = parseFloat(this.currentOperand);
        if (isNaN(prev) || isNaN(current)) return;

        switch (this.operation) {
            case 'add':
                computation = prev + current;
                break;
            case 'subtract':
                computation = prev - current;
                break;
            case 'multiply':
                computation = prev * current;
                break;
            case 'divide':
                if (current === 0) {
                    computation = 'Error';
                } else {
                    computation = prev / current;
                }
                break;
            case 'power':
                computation = Math.pow(prev, current);
                break;
            default:
                return;
        }
        this.currentOperand = computation.toString();
        if (this.currentOperand !== 'Error') {
            this.currentOperand = parseFloat(Number(computation).toFixed(10)).toString();
        }
        this.operation = undefined;
        this.previousOperand = '';
        this.shouldResetScreen = true;
    }

    getDisplayNumber(number) {
        if (number === 'Error' || number === '-') return number;
        if (!number) return '';
        const stringNumber = number.toString();
        const integerDigits = parseFloat(stringNumber.split('.')[0]);
        const decimalDigits = stringNumber.split('.')[1];
        let integerDisplay;
        if (isNaN(integerDigits)) {
            integerDisplay = '';
        } else {
            integerDisplay = integerDigits.toLocaleString('en', { maximumFractionDigits: 0 });
        }
        if (decimalDigits != null) {
            return `${integerDisplay}.${decimalDigits}`;
        } else {
            return integerDisplay;
        }
    }

    updateDisplay() {
        this.currentElement.innerText = this.getDisplayNumber(this.currentOperand);
        if (this.operation != null) {
            let symbol = '';
            switch(this.operation) {
                case 'add': symbol = '+'; break;
                case 'subtract': symbol = '−'; break;
                case 'multiply': symbol = '×'; break;
                case 'divide': symbol = '÷'; break;
                case 'power': symbol = '^'; break;
            }
            this.historyElement.innerText = `${this.getDisplayNumber(this.previousOperand)} ${symbol}`;
        } else {
            this.historyElement.innerText = '';
        }
    }
}

const historyElement = document.getElementById('history');
const currentElement = document.getElementById('current');
const calculator = new Calculator(historyElement, currentElement);

document.querySelectorAll('.btn').forEach(button => {
    button.addEventListener('click', () => {
        // Find which type of button was clicked
        if (button.classList.contains('number')) {
            calculator.appendNumber(button.innerText);
            calculator.updateDisplay();
        } else if (button.dataset.action) {
            const action = button.dataset.action;
            if (action === 'clear') {
                calculator.clear();
                calculator.updateDisplay();
            } else if (action === 'delete') {
                calculator.delete();
                calculator.updateDisplay();
            } else if (action === 'calculate') {
                calculator.compute();
                calculator.updateDisplay();
            } else {
                calculator.chooseOperation(action);
                calculator.updateDisplay();
            }
        }
    });
});

// Keyboard support
document.addEventListener('keydown', (e) => {
    if ((e.key >= 0 && e.key <= 9) || e.key === '.') {
        calculator.appendNumber(e.key);
        calculator.updateDisplay();
    }
    if (e.key === '=' || e.key === 'Enter') {
        e.preventDefault();
        calculator.compute();
        calculator.updateDisplay();
    }
    if (e.key === 'Backspace') {
        calculator.delete();
        calculator.updateDisplay();
    }
    if (e.key === 'Escape') {
        calculator.clear();
        calculator.updateDisplay();
    }
    if (e.key === '+') { calculator.chooseOperation('add'); calculator.updateDisplay(); }
    if (e.key === '-') { calculator.chooseOperation('subtract'); calculator.updateDisplay(); }
    if (e.key === '*') { calculator.chooseOperation('multiply'); calculator.updateDisplay(); }
    if (e.key === '/') { 
        e.preventDefault();
        calculator.chooseOperation('divide'); 
        calculator.updateDisplay(); 
    }
});
