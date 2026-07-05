document.addEventListener('DOMContentLoaded', () => {
    
    // ==========================================
    // 1. EFECTO SCROLL EN EL HEADER
    // ==========================================
    const header = document.getElementById('header');
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    });

    // ==========================================
    // 2. MENÚ MÓVIL (BURGER MENU)
    // ==========================================
    const burgerMenu = document.getElementById('burger-menu');
    const navbar = document.getElementById('navbar');
    
    burgerMenu.addEventListener('click', () => {
        navbar.classList.toggle('active');
        burgerMenu.classList.toggle('active');
        
        // Animación de barras
        const bars = burgerMenu.querySelectorAll('.burger-bar');
        if (navbar.classList.contains('active')) {
            bars[0].style.transform = 'rotate(45deg) translate(5px, 6px)';
            bars[1].style.opacity = '0';
            bars[2].style.transform = 'rotate(-45deg) translate(5px, -6px)';
        } else {
            bars[0].style.transform = 'none';
            bars[1].style.opacity = '1';
            bars[2].style.transform = 'none';
        }
    });

    // Cerrar menú al hacer clic en un enlace (móvil)
    const navLinks = navbar.querySelectorAll('a');
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            if (navbar.classList.contains('active')) {
                navbar.classList.remove('active');
                burgerMenu.classList.remove('active');
                
                const bars = burgerMenu.querySelectorAll('.burger-bar');
                bars[0].style.transform = 'none';
                bars[1].style.opacity = '1';
                bars[2].style.transform = 'none';
            }
        });
    });

    // ==========================================
    // 3. PERSPECTIVA 3D DOCKUP EN EL HERO
    // ==========================================
    const heroSection = document.getElementById('home');
    const mockup = document.getElementById('dashboard-mockup');
    
    if (heroSection && mockup) {
        heroSection.addEventListener('mousemove', (e) => {
            const rect = heroSection.getBoundingClientRect();
            // Calcular posición relativa del cursor dentro del Hero
            const x = e.clientX - rect.left - rect.width / 2;
            const y = e.clientY - rect.top - rect.height / 2;
            
            // Rotar basado en coordenadas relativas (limitar ángulo maximo)
            const rotateX = -(y / rect.height) * 20; // max 10 grados
            const rotateY = (x / rect.width) * 20;   // max 10 grados
            
            mockup.style.transform = `rotateX(${10 + rotateX}deg) rotateY(${-18 + rotateY}deg) rotateZ(3deg)`;
        });
        
        // Resetear inclinación al salir
        heroSection.addEventListener('mouseleave', () => {
            mockup.style.transform = 'rotateX(10deg) rotateY(-18deg) rotateZ(3deg)';
            mockup.style.transition = 'transform 0.5s ease';
        });
        
        heroSection.addEventListener('mouseenter', () => {
            mockup.style.transition = 'none';
        });
    }

    // ==========================================
    // 4. ACORDEÓN DE PREGUNTAS FRECUENTES (FAQ)
    // ==========================================
    const faqItems = document.querySelectorAll('.faq-item');
    
    faqItems.forEach(item => {
        const question = item.querySelector('.faq-question');
        const answer = item.querySelector('.faq-answer');
        
        question.addEventListener('click', () => {
            const isActive = item.classList.contains('active');
            
            // Cerrar todos los demás acordeones antes
            faqItems.forEach(otherItem => {
                otherItem.classList.remove('active');
                otherItem.querySelector('.faq-answer').style.maxHeight = '0';
            });
            
            // Abrir / Cerrar actual
            if (!isActive) {
                item.classList.add('active');
                // Asignar elscrollHeight nativo para una animación fluida
                answer.style.maxHeight = answer.scrollHeight + 'px';
            } else {
                item.classList.remove('active');
                answer.style.maxHeight = '0';
            }
        });
    });

    // ==========================================
    // 5. INTERACCIONES DEL FORMULARIO Y ÉXITO
    // ==========================================
    const form = document.getElementById('berry-contact-form');
    const successBox = document.getElementById('form-success-box');
    const submitBtn = document.getElementById('form-submit-btn');
    
    if (form && successBox) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            // Deshabilitar botón y simular carga
            submitBtn.disabled = true;
            submitBtn.innerHTML = 'Enviando datos... <i class="fa-solid fa-spinner fa-spin"></i>';
            
            // Simular petición AJAX
            setTimeout(() => {
                form.style.display = 'none';
                successBox.style.display = 'flex';
                
                // Efecto confeti de consola (sutil)
                console.log('%c🎉 ¡BerryGood! Lead captado con éxito en el pipeline corporativo.', 'color: #f43f5e; font-size: 1.2rem; font-weight: bold;');
            }, 1500);
        });
    }

    // ==========================================
    // 6. RAYOS DE ENERGÍA INTERACTIVOS EN SERVICIOS
    // ==========================================
    const serviceCards = document.querySelectorAll('.service-card');
    const laserBeams = [
        document.querySelector('.beam-tl'),
        document.querySelector('.beam-tr'),
        document.querySelector('.beam-bl'),
        document.querySelector('.beam-br')
    ];
    
    serviceCards.forEach((card, index) => {
        if (!laserBeams[index]) return;
        
        card.addEventListener('mouseenter', () => {
            laserBeams[index].classList.add('highlighted');
        });
        
        card.addEventListener('mouseleave', () => {
            laserBeams[index].classList.remove('highlighted');
        });
    });
});

// Función global para resetear el formulario
window.resetForm = () => {
    const form = document.getElementById('berry-contact-form');
    const successBox = document.getElementById('form-success-box');
    const submitBtn = document.getElementById('form-submit-btn');
    
    if (form && successBox) {
        form.reset();
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Reservar Consultoría Gratis <i class="fa-solid fa-paper-plane"></i>';
        
        successBox.style.display = 'none';
        form.style.display = 'flex';
    }
};
