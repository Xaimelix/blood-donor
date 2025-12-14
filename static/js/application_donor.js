let baseurl = 'http://127.0.0.1:5000';
let selectedPlaceId = null;
let selectedPlaceData = null;
let selectedDate = null;
let selectedTime = null;

// Ждем загрузки DOM
document.addEventListener('DOMContentLoaded', function() {
    const hospitalButtons = document.querySelectorAll('.hospital-button');
    const hospitalsSection = document.getElementById('hospitals-section');
    const applicationsResults = document.getElementById('applications-results');
    const backToHospitalsBtn = document.getElementById('back-to-hospitals-btn');

    // Обработчик клика на кнопки больниц
    hospitalButtons.forEach(button => {
        button.addEventListener('click', function() {
            const placeId = this.getAttribute('data-place-id');
            loadApplicationsByPlace(placeId);
        });
    });

    // Обработчик кнопки "Назад к выбору больницы"
    if (backToHospitalsBtn) {
        backToHospitalsBtn.addEventListener('click', function() {
            hospitalsSection.style.display = 'block';
            applicationsResults.style.display = 'none';
            selectedPlaceId = null;
            selectedPlaceData = null;
            selectedDate = null;
            selectedTime = null;
        });
    }

    // Функция для загрузки заявок по месту
    function loadApplicationsByPlace(placeId) {
        // Формируем URL правильно
        const url = baseurl + '/' + 'applications' + '/' + 'place' + '/' + placeId;
        
        fetch(url, {
            method: 'GET',
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Ошибка при получении данных');
                }
                return response.json();
            })
            .then(data => {
                console.log('Заявки для места ' + placeId + ':', data);
                
                // Сохраняем данные места и заявки в JSON (localStorage)
                selectedPlaceId = placeId;
                selectedPlaceData = {
                    place_id: placeId,
                    applications: data,
                    selected_at: new Date().toISOString()
                };
                
                // Сохраняем в localStorage
                localStorage.setItem('selectedHospital', JSON.stringify(selectedPlaceData));
                
                displayCalendarAndRegistration(data, placeId);
            })
            .catch(error => {
                console.error('Ошибка:', error);
                displayError(error);
            });
    }

    // Функция для отображения календаря и формы регистрации
    function displayCalendarAndRegistration(applications, placeId) {
        // Скрываем секцию с кнопками
        hospitalsSection.style.display = 'none';
        
        // Показываем секцию с результатами
        applicationsResults.style.display = 'block';
        
        // Создаем календарь месяцев
        createMonthsCalendar();
        
        // Инициализируем форму регистрации
        initializeRegistrationForm(applications);
    }

    // Функция для создания календаря месяцев
    function createMonthsCalendar() {
        const monthsList = document.getElementById('months-list');
        if (!monthsList) return;
        
        monthsList.innerHTML = '';
        
        const now = new Date();
        const currentYear = now.getFullYear();
        const currentMonth = now.getMonth();
        
        // Создаем 12 месяцев
        for (let i = 0; i < 12; i++) {
            const monthIndex = (currentMonth + i) % 12;
            const year = currentYear + Math.floor((currentMonth + i) / 12);
            const monthDate = new Date(year, monthIndex, 1);
            
            const monthItem = document.createElement('div');
            monthItem.className = 'month-item';
            monthItem.textContent = getMonthName(monthDate);
            monthItem.dataset.month = monthIndex;
            monthItem.dataset.year = year;
            
            // Отмечаем текущий месяц
            if (i === 0) {
                monthItem.classList.add('active');
                selectedDate = new Date(year, monthIndex, 1);
            }
            
            monthItem.addEventListener('click', function() {
                // Убираем активный класс со всех месяцев
                document.querySelectorAll('.month-item').forEach(item => {
                    item.classList.remove('active');
                });
                
                // Добавляем активный класс выбранному месяцу
                this.classList.add('active');
                
                const month = parseInt(this.dataset.month);
                const year = parseInt(this.dataset.year);
                selectedDate = new Date(year, month, 1);
                
                // Обновляем дни месяца и форму регистрации
                updateDaysForMonth(year, month);
            });
            
            monthsList.appendChild(monthItem);
        }
        
        // Инициализируем дни для текущего месяца
        updateDaysForMonth(currentYear, currentMonth);
    }

    // Функция для обновления дней месяца
    function updateDaysForMonth(year, month) {
        const daysInMonth = new Date(year, month + 1, 0).getDate();
        const firstDayOfWeek = new Date(year, month, 1).getDay();
        // Преобразуем: воскресенье (0) -> 6, понедельник (1) -> 0, и т.д.
        const firstDay = firstDayOfWeek === 0 ? 6 : firstDayOfWeek - 1;
        const now = new Date();
        const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
        
        // Находим контейнер для дней или создаем его
        let daysContainer = document.getElementById('days-container');
        if (!daysContainer) {
            const monthsList = document.getElementById('months-list');
            if (monthsList && monthsList.parentNode) {
                daysContainer = document.createElement('div');
                daysContainer.id = 'days-container';
                daysContainer.className = 'days-container';
                monthsList.parentNode.insertBefore(daysContainer, monthsList.nextSibling);
            } else {
                return;
            }
        }
        
        daysContainer.innerHTML = '';
        
        // Создаем заголовок с названием месяца
        const monthHeader = document.createElement('div');
        monthHeader.className = 'month-days-header';
        monthHeader.textContent = getMonthName(new Date(year, month, 1)) + ' ' + year;
        daysContainer.appendChild(monthHeader);
        
        // Создаем сетку дней
        const daysGrid = document.createElement('div');
        daysGrid.className = 'days-grid';
        
        // Пустые ячейки для дней недели перед первым днем месяца (понедельник = 0)
        for (let i = 0; i < firstDay; i++) {
            const emptyCell = document.createElement('div');
            emptyCell.className = 'day-cell empty';
            daysGrid.appendChild(emptyCell);
        }
        
        // Ячейки с днями
        for (let day = 1; day <= daysInMonth; day++) {
            const dayCell = document.createElement('div');
            dayCell.className = 'day-cell';
            dayCell.textContent = day;
            
            const cellDate = new Date(year, month, day);
            
            // Отключаем прошедшие даты
            if (cellDate < today) {
                dayCell.classList.add('disabled');
            } else {
                dayCell.addEventListener('click', function() {
                    // Убираем активный класс со всех дней
                    document.querySelectorAll('.day-cell').forEach(cell => {
                        cell.classList.remove('active');
                    });
                    
                    // Добавляем активный класс выбранному дню
                    this.classList.add('active');
                    
                    selectedDate = new Date(year, month, day);
                    
                    // Обновляем форму регистрации
                    updateRegistrationForm();
                });
            }
            
            daysGrid.appendChild(dayCell);
        }
        
        daysContainer.appendChild(daysGrid);
    }

    // Функция для обновления формы регистрации
    function updateRegistrationForm() {
        const timeSlotsContainer = document.getElementById('time-slots-container');
        const selectedDateTitle = document.getElementById('selected-date-title');
        const registrationActions = document.getElementById('registration-actions');
        
        if (!selectedDate || !timeSlotsContainer) return;
        
        // Обновляем заголовок
        if (selectedDateTitle) {
            const dateStr = formatDateLong(selectedDate);
            selectedDateTitle.textContent = 'Выберите время на ' + dateStr;
        }
        
        // Очищаем контейнер временных слотов
        timeSlotsContainer.innerHTML = '';
        
        // Создаем временные слоты с 7:00 до 13:00
        for (let hour = 7; hour <= 13; hour++) {
            const timeSlot = document.createElement('div');
            timeSlot.className = 'time-slot';
            timeSlot.textContent = formatTimeSlot(hour);
            timeSlot.dataset.hour = hour;
            
            timeSlot.addEventListener('click', function() {
                // Убираем активный класс со всех слотов
                document.querySelectorAll('.time-slot').forEach(slot => {
                    slot.classList.remove('active');
                });
                
                // Добавляем активный класс выбранному слоту
                this.classList.add('active');
                
                selectedTime = hour;
                
                // Показываем кнопку регистрации
                if (registrationActions) {
                    registrationActions.style.display = 'block';
                }
            });
            
            timeSlotsContainer.appendChild(timeSlot);
        }
        
        // Показываем кнопку регистрации если время уже выбрано
        if (registrationActions && selectedTime !== null) {
            registrationActions.style.display = 'block';
        }
    }

    // Инициализация формы регистрации
    function initializeRegistrationForm(applications) {
        const submitBtn = document.getElementById('submit-registration-btn');
        
        if (submitBtn) {
            submitBtn.addEventListener('click', function() {
                if (!selectedDate || selectedTime === null) {
                    alert('Пожалуйста, выберите дату и время');
                    return;
                }
                
                submitRegistration();
            });
        }
    }

    // Функция для отправки регистрации
    function submitRegistration() {
        if (!selectedPlaceId || !selectedDate || selectedTime === null) {
            alert('Пожалуйста, заполните все поля');
            return;
        }
        
        // Формируем дату и время в ISO формате
        const dateTime = new Date(selectedDate);
        dateTime.setHours(selectedTime, 0, 0, 0);
        
        const dateISO = dateTime.toISOString().split('T')[0] + 'T00:00:00Z';
        const timeISO = dateTime.toISOString();
        
        // Данные для отправки
        const registrationData = {
            place_id: parseInt(selectedPlaceId),
            status: 'открыта',
            date: dateISO,
            time: timeISO,
            type: 'кровь'
        };
        
        // Обновляем JSON данные пользователя
        if (selectedPlaceData) {
            selectedPlaceData.selected_date = dateISO;
            selectedPlaceData.selected_time = timeISO;
            selectedPlaceData.registration_data = registrationData;
            localStorage.setItem('selectedHospital', JSON.stringify(selectedPlaceData));
        }
        
        // Формируем URL для POST запроса
        const url = baseurl + '/' + 'applications' + '/' + '';
        
        fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(registrationData)
        })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(err => {
                        throw new Error(err.detail || 'Ошибка при создании заявки');
                    });
                }
                return response.json();
            })
            .then(data => {
                console.log('Заявка создана:', data);
                showSuccessModal(dateTime);
            })
            .catch(error => {
                console.error('Ошибка:', error);
                showErrorModal(error.message);
            });
    }

    // Функция для отображения ошибки
    function displayError(error) {
        hospitalsSection.style.display = 'none';
        applicationsResults.style.display = 'block';
        
        const timeSlotsContainer = document.getElementById('time-slots-container');
        if (timeSlotsContainer) {
            timeSlotsContainer.innerHTML = `
                <div class="error-message">
                    <h2>Ошибка</h2>
                    <p>${error.message}</p>
                </div>
            `;
        }
    }

    // Вспомогательные функции
    function getMonthName(date) {
        const months = [
            'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
            'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
        ];
        return months[date.getMonth()];
    }

    function formatDateLong(date) {
        return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
    }

    function formatTimeSlot(hour) {
        return String(hour).padStart(2, '0') + ':00';
    }

    // Функция для показа модального окна успешной записи
    function showSuccessModal(dateTime) {
        const modal = document.getElementById('success-modal');
        const modalInfo = document.getElementById('success-modal-info');
        const modalButton = document.getElementById('success-modal-button');
        const modalClose = document.getElementById('success-modal-close');
        
        if (!modal) return;
        
        // Форматируем дату и время для отображения
        const dateStr = formatDateLong(dateTime);
        const timeStr = formatTimeSlot(selectedTime);
        
        // Добавляем информацию о записи
        if (modalInfo) {
            modalInfo.innerHTML = `
                <div class="success-info-item">
                    <span class="success-info-label">📅 Дата:</span>
                    <span class="success-info-value">${dateStr}</span>
                </div>
                <div class="success-info-item">
                    <span class="success-info-label">🕐 Время:</span>
                    <span class="success-info-value">${timeStr}</span>
                </div>
            `;
        }
        
        // Показываем модальное окно
        modal.style.display = 'flex';
        
        // Обработчики закрытия
        if (modalButton) {
            modalButton.onclick = function() {
                modal.style.display = 'none';
                location.reload();
            };
        }
        
        if (modalClose) {
            modalClose.onclick = function() {
                modal.style.display = 'none';
                location.reload();
            };
        }
        
        // Закрытие при клике вне модального окна
        modal.onclick = function(e) {
            if (e.target === modal) {
                modal.style.display = 'none';
                location.reload();
            }
        };
    }

    // Функция для показа модального окна ошибки
    function showErrorModal(errorMessage) {
        const modal = document.getElementById('success-modal');
        const modalInfo = document.getElementById('success-modal-info');
        const modalEmoji = modal?.querySelector('.success-modal-emoji');
        const modalEmojiSmall = modal?.querySelector('.success-modal-emoji-small');
        const modalTitle = modal?.querySelector('.success-modal-title');
        const modalMessage = modal?.querySelector('.success-modal-message');
        const modalSubmessage = modal?.querySelector('.success-modal-submessage');
        const modalButton = document.getElementById('success-modal-button');
        const modalClose = document.getElementById('success-modal-close');
        
        if (!modal) {
            alert('Ошибка при создании заявки: ' + errorMessage);
            return;
        }
        
        // Изменяем содержимое для ошибки
        if (modalEmoji) modalEmoji.textContent = '⚠️';
        if (modalEmojiSmall) modalEmojiSmall.textContent = '';
        if (modalTitle) modalTitle.textContent = 'Ошибка';
        if (modalMessage) modalMessage.textContent = 'Не удалось создать заявку';
        if (modalSubmessage) modalSubmessage.textContent = errorMessage;
        if (modalInfo) modalInfo.innerHTML = '';
        
        // Показываем модальное окно
        modal.style.display = 'flex';
        
        // Обработчики закрытия
        if (modalButton) {
            modalButton.onclick = function() {
                modal.style.display = 'none';
            };
        }
        
        if (modalClose) {
            modalClose.onclick = function() {
                modal.style.display = 'none';
            };
        }
        
        // Закрытие при клике вне модального окна
        modal.onclick = function(e) {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        };
    }
});
