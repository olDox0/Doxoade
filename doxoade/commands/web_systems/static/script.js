// static/script.js
'use strict';

class Counter {
    constructor() {
        this.count = 0;
        this.countEl = document.getElementById('count');
        this.incrementBtn = document.getElementById('increment');
        this.decrementBtn = document.getElementById('decrement');
        
        this.init();
    }
    
    init() {
        this.incrementBtn.addEventListener('click', () => this.increment());
        this.decrementBtn.addEventListener('click', () => this.decrement());
        this.updateDisplay();
        
        console.log('[Counter] initialized');
    }
    
    increment() {
        this.count++;
        this.updateDisplay();
        this.log('incremented');
    }
    
    decrement() {
        this.count--;
        this.updateDisplay();
        this.log('decremented');
    }
    
    updateDisplay() {
        this.countEl.textContent = this.count;
        this.countEl.style.transform = 'scale(1.2)';
        setTimeout(() => {
            this.countEl.style.transform = 'scale(1)';
        }, 100);
    }
    
    log(action) {
        console.log(`[Counter] ${action}: ${this.count}`);
    }
}

class App {
    constructor() {
        this.counter = null;
        this.init();
    }
    
    init() {
        console.log('[App] initializing...');
        
        this.counter = new Counter();
        
        console.log('[App] initialized');
    }
}

// Inicializa quando DOM estiver pronto
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => new App());
} else {
    new App();
}
