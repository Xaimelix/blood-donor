let baseurl = window.location.origin;
let selectedPlaceId = null;
let selectedPlaceData = null;
let selectedDate = null;
let selectedTime = null;
let availableApplications = []; // Список доступных слотов

// Ждем загрузки DOM
document.addEventListener('DOMContentLoaded', function() {
    const hospitalsSection = document.getElementById('hospitals-section');
    const applicationsResults = document.getElementById('applications-results');
    const hospitalsButtonsContainer = document.getElementById('hospitals-buttons');

    // Загружаем список больниц при загрузке страницы
    loadPlacesList();

    // Функция для загрузки списка больниц
    function loadPlacesList() {
        // Проверяем наличие контейнера
        if (!hospitalsButtonsContainer) {
            console.error('Контейнер hospitals-buttons не найден на странице');
            return;
        }
        
        const url = baseurl + 'places/';
        console.log('Запрос к:', url);    // Отладка
        
        fetch(url, {
            method: 'GET',
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Ошибка при получении списка больниц');
                }
                return response.json();
            })
            .then(places => {
                console.log('Загружены больницы:', places);
                
                // Проверяем, что ответ - массив
                if (!Array.isArray(places)) {
                    throw new Error('Некорректный формат ответа от сервера');
                }
                
                // Очищаем контейнер
                hospitalsButtonsContainer.innerHTML = '';
                
                // Создаем кнопки для каждой больницы
                places.forEach(place => {
                    // Валидация данных больницы
                    if (!place || typeof place.id === 'undefined' || !place.name) {
                        console.warn('Пропущена больница с некорректными данными:', place);
                        return;
                    }
                    
                    // Создаем обертку для кнопки
                    const buttonWrapper = document.createElement('div');
                    buttonWrapper.className = 'hospital-button-wrapper';
                    
                    // Создаем иконку больницы
                    const icon = document.createElement('div');
                    icon.className = 'hospital-icon';
                    icon.textContent = '🏥';
                    icon.setAttribute('aria-hidden', 'true'); // Для доступности
                    
                    // Создаем кнопку
                    const button = document.createElement('button');
                    button.className = 'hospital-button';
                    button.setAttribute('data-place-id', place.id);
                    button.setAttribute('type', 'button'); // Явно указываем тип кнопки
                    button.textContent = place.name;
                    
                    // Добавляем обработчик клика
                    button.addEventListener('click', function() {
                        const placeId = this.getAttribute('data-place-id');
                        if (placeId) {
                            loadApplicationsByPlace(placeId);
                        }
                    });
                    
                    // Собираем структуру: wrapper -> icon + button
                    buttonWrapper.appendChild(icon);
                    buttonWrapper.appendChild(button);
                    hospitalsButtonsContainer.appendChild(buttonWrapper);
                });
                
                // Если больниц нет, показываем сообщение
                if (places.length === 0) {
                    const noPlacesMessage = document.createElement('p');
                    noPlacesMessage.textContent = 'Больницы не найдены';
                    noPlacesMessage.style.textAlign = 'center';
                    noPlacesMessage.style.padding = '40px';
                    noPlacesMessage.style.color = 'var(--gray)';
                    hospitalsButtonsContainer.appendChild(noPlacesMessage);
                }
            })
            .catch(error => {
                console.error('Ошибка при загрузке списка больниц:', error);
                hospitalsButtonsContainer.innerHTML = '<p style="text-align: center; padding: 40px; color: var(--red);">Ошибка при загрузке списка больниц. Попробуйте обновить страницу.</p>';
            });
    }

    // Обработчик кнопки "Назад к выбору больницы" устанавливается в createCalendarAndFormStructure()

    // Функция для загрузки заявок по месту
    // Вызывается при клике на кнопку больницы
    function loadApplicationsByPlace(placeId) {
        console.log('Загрузка заявок для больницы с ID:', placeId);
        
        // Формируем URL для получения заявок конкретной больницы
        // Endpoint: GET /applications/place/{place_id}
        const url = baseurl + '/applications/place/' + placeId;
        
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
                
                // Сохраняем доступные слоты в глобальную переменную
                availableApplications = data;
                
                // Сохраняем данные места и заявки для дальнейшего использования
                selectedPlaceId = placeId;
                selectedPlaceData = {
                    place_id: placeId,
                    applications: data,
                    selected_at: new Date().toISOString()
                };
                
                // Сохраняем в localStorage для возможности восстановления при перезагрузке
                localStorage.setItem('selectedHospital', JSON.stringify(selectedPlaceData));
                
                // Переходим к отображению календаря и формы регистрации
                displayCalendarAndRegistration(data, placeId);
            })
            .catch(error => {
                console.error('Ошибка при загрузке заявок:', error);
                displayError(error);
            });
    }

    // Функция для отображения календаря и формы регистрации
    // Вызывается после успешной загрузки заявок для выбранной больницы
    function displayCalendarAndRegistration(applications, placeId) {
        console.log('Отображение календаря для больницы', placeId, 'с', applications.length, 'заявками');
        
        // Скрываем секцию с кнопками выбора больниц
        hospitalsSection.style.display = 'none';
        
        // Показываем секцию с календарем и формой регистрации
        applicationsResults.style.display = 'block';
        
        // Сначала создаем HTML структуру для календаря и формы регистрации
        createCalendarAndFormStructure();
        
        // Затем создаем календарь месяцев (12 месяцев вперед от текущего)
        createMonthsCalendar();
        
        // Инициализируем форму регистрации с доступными заявками
        initializeRegistrationForm(applications);
    }
    
    // Функция для создания HTML структуры календаря и формы регистрации
    function createCalendarAndFormStructure() {
        const resultsContent = document.getElementById('results-content');
        if (!resultsContent) {
            console.error('Контейнер results-content не найден');
            return;
        }
        
        // Очищаем содержимое
        resultsContent.innerHTML = '';
        
        // Создаем основной контейнер
        const calendarRegistrationContainer = document.createElement('div');
        calendarRegistrationContainer.className = 'calendar-registration-container';
        
        // Левая колонка - календарь месяцев
        const calendarMonthsSidebar = document.createElement('div');
        calendarMonthsSidebar.className = 'calendar-months-sidebar';
        
        const calendarSidebarTitle = document.createElement('div');
        calendarSidebarTitle.className = 'calendar-sidebar-title';
        calendarSidebarTitle.textContent = 'Выберите месяц';
        calendarMonthsSidebar.appendChild(calendarSidebarTitle);
        
        const monthsList = document.createElement('div');
        monthsList.id = 'months-list';
        monthsList.className = 'months-list';
        calendarMonthsSidebar.appendChild(monthsList);
        
        // Контейнер для дней месяца будет создан динамически
        const daysContainer = document.createElement('div');
        daysContainer.id = 'days-container';
        daysContainer.className = 'days-container';
        calendarMonthsSidebar.appendChild(daysContainer);
        
        // Правая колонка - форма регистрации
        const registrationFormSidebar = document.createElement('div');
        registrationFormSidebar.className = 'registration-form-sidebar';
        
        const registrationTitle = document.createElement('div');
        registrationTitle.className = 'registration-title';
        registrationTitle.textContent = 'Запись на донацию';
        registrationFormSidebar.appendChild(registrationTitle);
        
        const selectedDateTitle = document.createElement('div');
        selectedDateTitle.id = 'selected-date-title';
        selectedDateTitle.className = 'no-date-selected';
        selectedDateTitle.textContent = 'Выберите дату в календаре';
        registrationFormSidebar.appendChild(selectedDateTitle);
        
        const timeSlotsContainer = document.createElement('div');
        timeSlotsContainer.id = 'time-slots-container';
        timeSlotsContainer.className = 'time-slots-container';
        registrationFormSidebar.appendChild(timeSlotsContainer);
        
        const registrationActions = document.createElement('div');
        registrationActions.id = 'registration-actions';
        registrationActions.className = 'registration-actions';
        registrationActions.style.display = 'none';
        
        const submitBtn = document.createElement('button');
        submitBtn.id = 'submit-registration-btn';
        submitBtn.className = 'submit-registration-button';
        submitBtn.textContent = 'Записаться';
        registrationActions.appendChild(submitBtn);
        registrationFormSidebar.appendChild(registrationActions);
        
        // Кнопка "Назад к выбору больницы"
        const backButtonContainer = document.createElement('div');
        backButtonContainer.className = 'back-button-container';
        
        const backBtn = document.createElement('button');
        backBtn.id = 'back-to-hospitals-btn';
        backBtn.className = 'back-button';
        backBtn.textContent = '← Назад к выбору больницы';
        backButtonContainer.appendChild(backBtn);
        registrationFormSidebar.appendChild(backButtonContainer);
        
        // Собираем структуру
        calendarRegistrationContainer.appendChild(calendarMonthsSidebar);
        calendarRegistrationContainer.appendChild(registrationFormSidebar);
        resultsContent.appendChild(calendarRegistrationContainer);
        
        // Устанавливаем обработчик кнопки "Назад"
        if (backBtn) {
            backBtn.addEventListener('click', function() {
                hospitalsSection.style.display = 'block';
                applicationsResults.style.display = 'none';
                selectedPlaceId = null;
                selectedPlaceData = null;
                selectedDate = null;
                selectedTime = null;
            });
        }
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
        
        // Находим контейнер для дней (он должен быть создан в createCalendarAndFormStructure)
        const daysContainer = document.getElementById('days-container');
        if (!daysContainer) {
            console.error('Контейнер days-container не найден');
            return;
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
        
        // Сбрасываем выбранное время при смене даты
        selectedTime = null;
        if (registrationActions) {
            registrationActions.style.display = 'none';
        }
        
        // Обновляем заголовок
        if (selectedDateTitle) {
            const dateStr = formatDateLong(selectedDate);
            selectedDateTitle.textContent = 'Выберите время на ' + dateStr;
            selectedDateTitle.className = ''; // Убираем класс no-date-selected
        }
        
        // Очищаем контейнер временных слотов
        timeSlotsContainer.innerHTML = '';
        
        // Фильтруем доступные заявки для выбранной даты
        const selectedDateOnly = new Date(selectedDate.getFullYear(), selectedDate.getMonth(), selectedDate.getDate());
        const availableSlotsForDate = availableApplications.filter(app => {
            const appDate = new Date(app.date);
            const appDateOnly = new Date(appDate.getFullYear(), appDate.getMonth(), appDate.getDate());
            return appDateOnly.getTime() === selectedDateOnly.getTime();
        });
        
        console.log('Доступные слоты для выбранной даты:', availableSlotsForDate);
        
        // Если нет доступных слотов, показываем сообщение
        if (availableSlotsForDate.length === 0) {
            const noSlotsMessage = document.createElement('div');
            noSlotsMessage.className = 'no-date-selected';
            noSlotsMessage.textContent = 'На эту дату нет доступных слотов';
            timeSlotsContainer.appendChild(noSlotsMessage);
            return;
        }
        
        // Получаем уникальные часы из доступных заявок
        const availableHours = new Set();
        availableSlotsForDate.forEach(app => {
            const appTime = new Date(app.time);
            availableHours.add(appTime.getHours());
        });
        
        // Создаем временные слоты только для доступных часов
        const sortedHours = Array.from(availableHours).sort((a, b) => a - b);
        sortedHours.forEach(hour => {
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
        });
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
        
        // Формируем дату и время для сравнения
        const selectedDateTime = new Date(selectedDate);
        selectedDateTime.setHours(selectedTime, 0, 0, 0);
        
        // Находим соответствующий Application из загруженных слотов
        const matchingApplication = availableApplications.find(app => {
            // Получаем дату и время из Application
            const appDate = new Date(app.date);
            const appTime = new Date(app.time);
            
            // Сравниваем даты (только год, месяц, день)
            const appDateOnly = new Date(appDate.getFullYear(), appDate.getMonth(), appDate.getDate());
            const selectedDateOnly = new Date(selectedDateTime.getFullYear(), selectedDateTime.getMonth(), selectedDateTime.getDate());
            
            // Сравниваем время (только часы и минуты)
            const appHour = appTime.getHours();
            const selectedHour = selectedDateTime.getHours();
            
            // Проверяем, что place_id совпадает, даты совпадают и время совпадает
            return app.place_id === parseInt(selectedPlaceId) &&
                   appDateOnly.getTime() === selectedDateOnly.getTime() &&
                   appHour === selectedHour;
        });
        
        if (!matchingApplication) {
            alert('Не найден доступный слот для выбранной даты и времени. Пожалуйста, выберите другой слот.');
            return;
        }
        
        console.log('Найден слот для записи:', matchingApplication);
        
        // Получаем donor_id из localStorage (сохранен при входе на странице профиля)
        const donorId = localStorage.getItem('donor_id');
        if (!donorId) {
            alert('Ошибка: ID донора не найден. Пожалуйста, войдите в систему заново.');
            window.location.href = '/login';
            return;
        }
        
        // Формируем URL для POST запроса
        const url = baseurl + '/applications-to-donors/';
        
        // Подготавливаем данные для отправки
        const requestData = {
            application_id: matchingApplication.id,
            donor_id: parseInt(donorId),
            status: 'pending' // Статус по умолчанию для новой записи
        };
        
        console.log('Отправка данных:', requestData);
        
        fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include', // Важно: включаем cookies для передачи сессии
            body: JSON.stringify(requestData)
        })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(err => {
                        throw new Error(err.detail || 'Ошибка при записи на слот');
                    });
                }
                return response.json();
            })
            .then(data => {
                console.log('Запись на слот создана:', data);
                showSuccessModal(selectedDateTime);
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
        const modalEmoji = modal?.querySelector('.success-modal-emoji');
        const modalTitle = modal?.querySelector('.success-modal-title');
        const modalMessage = modal?.querySelector('.success-modal-message');
        const modalSubmessage = modal?.querySelector('.success-modal-submessage');
        
        if (!modal) {
            console.error('Модальное окно success-modal не найдено');
            alert('Запись успешно создана!');
            return;
        }
        
        // Восстанавливаем содержимое для успешной записи (на случай если ранее показывалась ошибка)
        if (modalEmoji) modalEmoji.textContent = '✅';
        if (modalTitle) modalTitle.textContent = 'Успешно!';
        if (modalMessage) modalMessage.textContent = 'Вы успешно записались на донацию';
        if (modalSubmessage) modalSubmessage.textContent = 'Детали вашей записи:';
        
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
