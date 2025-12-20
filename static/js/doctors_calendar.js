// Функция для получения названия дня недели на русском
function getDayName(date) {
    const days = ['Воскресенье', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота'];
    return days[date.getDay()];
}

// Функция для получения названия месяца на русском
function getMonthName(date) {
    const months = [
        'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
        'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
    ];
    return months[date.getMonth()];
}

// Функция для форматирования даты в формате DD.MM.YYYY
function formatDate(date) {
    const day = String(date.getDate()).padStart(2, '0');
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const year = date.getFullYear();
    return `${day}.${month}.${year}`;
}

// Функция для форматирования даты в длинном формате
function formatDateLong(date) {
    return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
}

// Функция для форматирования времени (HH:MM)
function formatTime(hour) {
    return String(hour).padStart(2, '0') + ':00';
}

// Текущий тип календаря
let currentCalendarType = 'day'; // 'day', '2days', 'week', 'month'
let currentDate = new Date();

// Генерация часов для разлинованного полотна (0-23)
function generateTimeSlots() {
    const slots = [];
    for (let i = 0; i < 24; i++) {
        slots.push(i);
    }
    return slots;
}

// Создание разлинованного полотна для дня
function createDayView(date) {
    const calendarBody = document.querySelector('.calendar-body');
    calendarBody.innerHTML = '';
    calendarBody.className = 'calendar-body calendar-day-view';
    
    const timeSlots = generateTimeSlots();
    const grid = document.createElement('div');
    grid.className = 'calendar-time-grid';
    
    // Левая колонка с временем
    const timeColumn = document.createElement('div');
    timeColumn.className = 'calendar-time-column';
    timeColumn.innerHTML = '<div class="time-header"></div>';
    
    timeSlots.forEach(hour => {
        const timeSlot = document.createElement('div');
        timeSlot.className = 'time-slot';
        timeSlot.textContent = formatTime(hour);
        timeColumn.appendChild(timeSlot);
    });
    
    // Правая колонка с разлинованным полотном
    const gridColumn = document.createElement('div');
    gridColumn.className = 'calendar-grid-column';
    
    // Заголовок с датой
    const dateHeader = document.createElement('div');
    dateHeader.className = 'date-header';
    dateHeader.innerHTML = `
        <div class="date-header-content">
            <span class="date-day-name">${getDayName(date)}</span>
            <span class="date-day-number">${formatDate(date)}</span>
        </div>
    `;
    gridColumn.appendChild(dateHeader);
    
    // Сетка времени
    const timeGrid = document.createElement('div');
    timeGrid.className = 'time-grid';
    
    timeSlots.forEach(hour => {
        const gridRow = document.createElement('div');
        gridRow.className = 'grid-row';
        gridRow.dataset.hour = hour;
        gridRow.dataset.date = formatDate(date);
        gridRow.addEventListener('click', function(e) {
            showApplicationForm(e, gridRow);
        });
        timeGrid.appendChild(gridRow);
    });
    
    gridColumn.appendChild(timeGrid);
    
    // Добавляем колонку времени в начало
    grid.appendChild(timeColumn);
    grid.appendChild(gridColumn);
    calendarBody.appendChild(grid);
    
    // Загружаем и отображаем слоты для этой даты
    loadAndRenderApplications(date);
}

// Создание разлинованного полотна для 2 дней
function create2DaysView(startDate) {
    const calendarBody = document.querySelector('.calendar-body');
    calendarBody.innerHTML = '';
    calendarBody.className = 'calendar-body calendar-2days-view';
    
    const timeSlots = generateTimeSlots();
    const grid = document.createElement('div');
    grid.className = 'calendar-time-grid';
    
    // Левая колонка с временем
    const timeColumn = document.createElement('div');
    timeColumn.className = 'calendar-time-column';
    timeColumn.innerHTML = '<div class="time-header"></div>';
    
    timeSlots.forEach(hour => {
        const timeSlot = document.createElement('div');
        timeSlot.className = 'time-slot';
        timeSlot.textContent = formatTime(hour);
        timeColumn.appendChild(timeSlot);
    });
    
    // Колонки для двух дней
    const dates = [new Date(startDate), new Date(startDate)];
    dates[1].setDate(dates[1].getDate() + 1);
    
    dates.forEach((date, dayIndex) => {
        const gridColumn = document.createElement('div');
        gridColumn.className = 'calendar-grid-column';
        
        // Заголовок с датой
        const dateHeader = document.createElement('div');
        dateHeader.className = 'date-header';
        dateHeader.innerHTML = `
            <div class="date-header-content">
                <span class="date-day-name">${getDayName(date)}</span>
                <span class="date-day-number">${formatDate(date)}</span>
            </div>
        `;
        gridColumn.appendChild(dateHeader);
        
        // Сетка времени
        const timeGrid = document.createElement('div');
        timeGrid.className = 'time-grid';
        
        timeSlots.forEach(hour => {
            const gridRow = document.createElement('div');
            gridRow.className = 'grid-row';
            gridRow.dataset.hour = hour;
            gridRow.dataset.date = formatDate(date);
            gridRow.addEventListener('click', function(e) {
                showApplicationForm(e, gridRow);
            });
            timeGrid.appendChild(gridRow);
        });
        
        gridColumn.appendChild(timeGrid);
        grid.appendChild(gridColumn);
    });
    
    // Добавляем колонку времени в начало
    grid.insertBefore(timeColumn, grid.firstChild);
    calendarBody.appendChild(grid);
}

// Создание разлинованного полотна для недели
function createWeekView(startDate) {
    const calendarBody = document.querySelector('.calendar-body');
    calendarBody.innerHTML = '';
    calendarBody.className = 'calendar-body calendar-week-view';
    
    const timeSlots = generateTimeSlots();
    const grid = document.createElement('div');
    grid.className = 'calendar-time-grid';
    
    // Левая колонка с временем
    const timeColumn = document.createElement('div');
    timeColumn.className = 'calendar-time-column';
    timeColumn.innerHTML = '<div class="time-header"></div>';
    
    timeSlots.forEach(hour => {
        const timeSlot = document.createElement('div');
        timeSlot.className = 'time-slot';
        timeSlot.textContent = formatTime(hour);
        timeColumn.appendChild(timeSlot);
    });
    
    // Получаем даты недели (понедельник - воскресенье)
    const weekDates = [];
    const start = new Date(startDate);
    // Находим понедельник
    const dayOfWeek = start.getDay();
    const diff = start.getDate() - dayOfWeek + (dayOfWeek === 0 ? -6 : 1);
    const monday = new Date(start.setDate(diff));
    
    for (let i = 0; i < 7; i++) {
        const date = new Date(monday);
        date.setDate(monday.getDate() + i);
        weekDates.push(date);
    }
    
    // Колонки для 7 дней
    weekDates.forEach(date => {
        const gridColumn = document.createElement('div');
        gridColumn.className = 'calendar-grid-column';
        
        // Заголовок с датой
        const dateHeader = document.createElement('div');
        dateHeader.className = 'date-header';
        dateHeader.innerHTML = `
            <div class="date-header-content">
                <span class="date-day-name">${getDayName(date).substring(0, 2)}</span>
                <span class="date-day-number">${date.getDate()}</span>
            </div>
        `;
        gridColumn.appendChild(dateHeader);
        
        // Сетка времени
        const timeGrid = document.createElement('div');
        timeGrid.className = 'time-grid';
        
        timeSlots.forEach(hour => {
            const gridRow = document.createElement('div');
            gridRow.className = 'grid-row';
            gridRow.dataset.hour = hour;
            gridRow.dataset.date = formatDate(date);
            gridRow.addEventListener('click', function(e) {
                showApplicationForm(e, gridRow);
            });
            timeGrid.appendChild(gridRow);
        });
        
        gridColumn.appendChild(timeGrid);
        grid.appendChild(gridColumn);
    });
    
    // Добавляем колонку времени в начало
    grid.insertBefore(timeColumn, grid.firstChild);
    calendarBody.appendChild(grid);
    
    // Загружаем и отображаем слоты для каждой даты недели
    weekDates.forEach(date => {
        loadAndRenderApplications(date);
    });
}

// Создание заглушки для месяца
function createMonthView() {
    const calendarBody = document.querySelector('.calendar-body');
    calendarBody.innerHTML = '';
    calendarBody.className = 'calendar-body calendar-month-view';
    
    const placeholder = document.createElement('div');
    placeholder.className = 'month-placeholder';
    placeholder.innerHTML = '<p>Вид "Месяц" находится в разработке</p>';
    calendarBody.appendChild(placeholder);
}

// Функция для обновления календаря в зависимости от типа
function updateCalendar() {
    const now = new Date();
    
    switch (currentCalendarType) {
        case 'day':
            // Для вида "Сегодня" всегда показываем текущую дату
            createDayView(now);
            break;
        case '2days':
            // Для вида "Сегодня и завтра" показываем текущую дату и завтра
            create2DaysView(now);
            break;
        case 'week':
            // Для недели используем currentDate для навигации
            createWeekView(currentDate);
            break;
        case 'month':
            createMonthView();
            break;
    }
}

// Инициализация календаря при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    const now = new Date();
    currentDate = new Date(now);
    
    // Обновление заголовка календаря
    const calendarTitle = document.getElementById('calendar-month-year');
    if (calendarTitle) {
        calendarTitle.textContent = `${getMonthName(now)} ${now.getFullYear()}`;
    }
    
    // Обработчики для кнопок навигации по месяцам
    let currentMonth = now.getMonth();
    let currentYear = now.getFullYear();
    
    const prevButton = document.getElementById('prev-month');
    const nextButton = document.getElementById('next-month');
    
    function updateCalendarTitle() {
        const date = new Date(currentYear, currentMonth, 1);
        if (calendarTitle) {
            calendarTitle.textContent = `${getMonthName(date)} ${currentYear}`;
        }
        currentDate = new Date(currentYear, currentMonth, now.getDate());
        updateCalendar();
    }
    
    if (prevButton) {
        prevButton.addEventListener('click', function() {
            currentMonth--;
            if (currentMonth < 0) {
                currentMonth = 11;
                currentYear--;
            }
            updateCalendarTitle();
        });
    }
    
    if (nextButton) {
        nextButton.addEventListener('click', function() {
            currentMonth++;
            if (currentMonth > 11) {
                currentMonth = 0;
                currentYear++;
            }
            updateCalendarTitle();
        });
    }
    
    // Обработчики для выбора типа календаря
    const typeButton = document.getElementById('calendar-type-button');
    const typeMenu = document.querySelector('.calendar-type-menu');
    
    if (typeButton && typeMenu) {
        // Показ/скрытие меню
        typeButton.addEventListener('click', function(e) {
            e.stopPropagation();
            typeMenu.classList.toggle('active');
        });
        
        // Закрытие меню при клике вне его
        document.addEventListener('click', function(e) {
            if (!typeButton.contains(e.target) && !typeMenu.contains(e.target)) {
                typeMenu.classList.remove('active');
            }
        });
        
        // Обработчики для кнопок выбора типа
        const dayButton = document.getElementById('calendar-type-menu-button-1');
        const twoDaysButton = document.getElementById('calendar-type-menu-button-2');
        const weekButton = document.getElementById('calendar-type-menu-button-3');
        const monthButton = document.getElementById('calendar-type-menu-button-4');
        
        if (dayButton) {
            dayButton.addEventListener('click', function() {
                currentCalendarType = 'day';
                typeButton.textContent = 'Сегодня';
                typeMenu.classList.remove('active');
                updateCalendar();
            });
        }
        
        if (twoDaysButton) {
            twoDaysButton.addEventListener('click', function() {
                currentCalendarType = '2days';
                typeButton.textContent = 'Сегодня и завтра';
                typeMenu.classList.remove('active');
                updateCalendar();
            });
        }
        
        if (weekButton) {
            weekButton.addEventListener('click', function() {
                currentCalendarType = 'week';
                typeButton.textContent = 'Неделя';
                typeMenu.classList.remove('active');
                updateCalendar();
            });
        }
        
        if (monthButton) {
            monthButton.addEventListener('click', function() {
                currentCalendarType = 'month';
                typeButton.textContent = 'Месяц';
                typeMenu.classList.remove('active');
                updateCalendar();
            });
        }
    }
    
    // Инициализация календаря с видом "Сегодня" по умолчанию
    if (typeButton) {
        typeButton.textContent = 'Сегодня';
    }
    updateCalendar();
    
    console.log('Календарь инициализирован');
    
    // Инициализация формы создания заявки
    initApplicationForm();
});

// Функция для преобразования даты из DD.MM.YYYY в ISO datetime
// Для поля date: создает полночь UTC выбранной даты (чтобы при извлечении даты получалась правильная дата)
// Для поля time: создает UTC время, соответствующее Moscow времени (hour, minutes)
function parseDateToISO(dateStr, hour, minutes = 0) {
    // dateStr в формате "DD.MM.YYYY"
    const [day, month, year] = dateStr.split('.');
    
    // Если hour = 0 и minutes = 0, это поле date - создаем полночь UTC выбранной даты
    if (hour === 0 && minutes === 0) {
        // Для поля date нужно сохранить полночь UTC выбранной даты
        // Это гарантирует, что при извлечении даты через func.date() мы получим правильную дату
        const date = new Date(Date.UTC(year, month - 1, day, 0, 0, 0));
        return date.toISOString();
    }
    
    // Для поля time: создаем UTC время, соответствующее Moscow времени
    // hour и minutes - это время в таймзоне Moscow (UTC+3)
    // Для конвертации в UTC вычитаем 3 часа
    const utcHour = hour;
    let utcDay = parseInt(day);
    let utcMonth = parseInt(month) - 1;
    let utcYear = parseInt(year);
    
    // Если час стал отрицательным, переходим на предыдущий день
    if (utcHour < 0) {
        const date = new Date(Date.UTC(utcYear, utcMonth, utcDay, utcHour + 24, minutes, 0));
        date.setUTCDate(date.getUTCDate() - 1);
        return date.toISOString();
    }
    
    const date = new Date(Date.UTC(utcYear, utcMonth, utcDay, utcHour, minutes, 0));
    return date.toISOString();
}

// Функция для преобразования даты в формат yyyy-mm-dd для API
function formatDateForAPI(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// Функция для парсинга времени из ISO datetime с учетом таймзоны Moscow (UTC+3)
function parseTimeFromISO(isoString) {
    // Парсим ISO строку в Date объект (это UTC время)
    const date = new Date(isoString);
    
    // Конвертируем из UTC
    const moscowTimeMs = date.getTime() + 3 * 60 * 60 * 1000;
    const moscowTime = new Date(moscowTimeMs);
    
    // Получаем час и минуты в таймзоне Moscow
    // Используем UTC методы, так как мы уже добавили смещение к UTC времени
    return {
        hour: moscowTime.getUTCHours(),
        minutes: moscowTime.getUTCMinutes()
    };
}

// Функция для расчета позиции слота в ячейке (в пикселях от верха)
function calculateSlotPosition(time) {
    // time = {hour, minutes}
    // Высота ячейки = 60px
    // Позиция зависит от минут: 0=0px, 15=15px, 30=30px, 45=45px
    const position = (time.minutes / 60) * 60; // процент от высоты ячейки
    return Math.round(position);
}

// Функция для загрузки заявок по дате через API
async function loadApplicationsForDate(date) {
    try {
        const dateStr = formatDateForAPI(date);
        const response = await fetch(`/applications/date/${dateStr}`);
        
        if (!response.ok) {
            console.error(`Failed to load applications for date ${dateStr}: ${response.status}`);
            return [];
        }
        
        const applications = await response.json();
        return applications;
    } catch (error) {
        console.error(`Error loading applications for date:`, error);
        return [];
    }
}

// Функция для отображения слота в ячейке календаря
function renderSlotInRow(gridRow, application, positionIndex) {
    // Парсим время из ISO строки
    const time = parseTimeFromISO(application.time);
    
    // Вычисляем позицию слота в ячейке
    const topPosition = calculateSlotPosition(time);
    
    // Форматируем время для отображения (HH:MM)
    const timeStr = `${String(time.hour).padStart(2, '0')}:${String(time.minutes).padStart(2, '0')}`;
    
    // Создаем элемент слота
    const slotElement = document.createElement('div');
    slotElement.className = 'application-slot';
    slotElement.setAttribute('data-position', positionIndex);
    slotElement.setAttribute('data-application-id', application.id);
    slotElement.setAttribute('data-type', application.type);
    slotElement.style.top = `${topPosition}px`;
    
    // Добавляем текст времени внутрь слота
    const timeText = document.createElement('span');
    timeText.className = 'application-slot-time';
    timeText.textContent = timeStr;
    slotElement.appendChild(timeText);
    
    // Добавляем tooltip с информацией о слоте
    slotElement.title = `Тип: ${application.type}, Время: ${timeStr}`;
    
    // Добавляем слот в ячейку
    gridRow.appendChild(slotElement);
}

// Функция для отображения всех слотов для даты
function renderApplicationsInCalendar(applications, date) {
    // Форматируем дату для поиска ячеек
    const dateStr = formatDate(date);
    
    // Группируем заявки по часам
    const applicationsByHour = {};
    applications.forEach(app => {
        const time = parseTimeFromISO(app.time);
        const hour = time.hour;
        
        if (!applicationsByHour[hour]) {
            applicationsByHour[hour] = [];
        }
        applicationsByHour[hour].push(app);
    });
    
    // Для каждого часа находим соответствующую grid-row и отображаем слоты
    Object.keys(applicationsByHour).forEach(hour => {
        const hourNum = parseInt(hour);
        const gridRow = document.querySelector(
            `.grid-row[data-hour="${hourNum}"][data-date="${dateStr}"]`
        );
        
        if (gridRow) {
            // Удаляем существующие слоты для этого часа (если есть)
            const existingSlots = gridRow.querySelectorAll('.application-slot');
            existingSlots.forEach(slot => slot.remove());
            
            // Отображаем все слоты для этого часа
            applicationsByHour[hour].forEach((app, index) => {
                renderSlotInRow(gridRow, app, index);
            });
        }
    });
}

// Функция для загрузки и отображения слотов
async function loadAndRenderApplications(date) {
    const applications = await loadApplicationsForDate(date);
    renderApplicationsInCalendar(applications, date);
}

// Функция для заполнения select времени опциями с интервалом 15 минут
function populateTimeSelect(selectElement, startHour) {
    // Очищаем select
    selectElement.innerHTML = '<option value="">Выберите время</option>';
    
    // Создаем опции для выбранного часа с интервалом 15 минут
    const minutes = [0, 15, 30, 45];
    minutes.forEach(min => {
        const option = document.createElement('option');
        const timeStr = `${String(startHour).padStart(2, '0')}:${String(min).padStart(2, '0')}`;
        option.value = timeStr;
        option.textContent = timeStr;
        selectElement.appendChild(option);
    });
    
    // Устанавливаем первое значение по умолчанию (например, 14:00)
    if (selectElement.options.length > 1) {
        selectElement.value = selectElement.options[1].value;
    }
}

// Функция для отображения формы создания заявки
function showApplicationForm(event, gridRow) {
    const popup = document.getElementById('application-form-popup');
    const overlay = document.getElementById('application-form-overlay');
    if (!popup || !overlay) return;
    
    const dateStr = gridRow.dataset.date;
    const hour = parseInt(gridRow.dataset.hour);
    
    // Заполняем поля формы
    document.getElementById('form-date').value = dateStr;
    
    // Заполняем select времени опциями с интервалом 15 минут
    const timeSelect = document.getElementById('form-time');
    populateTimeSelect(timeSelect, hour);
    
    document.getElementById('form-type').value = '';
    
    // Скрываем сообщения
    const messageDiv = document.getElementById('form-message');
    if (messageDiv) {
        messageDiv.style.display = 'none';
        messageDiv.textContent = '';
        messageDiv.className = 'form-message';
    }
    
    // Показываем overlay и форму
    overlay.classList.add('active');
    popup.style.display = 'block';
    
    // Останавливаем всплытие события
    if (event) {
        event.stopPropagation();
    }
}

// Функция для закрытия формы
function closeApplicationForm() {
    const popup = document.getElementById('application-form-popup');
    const overlay = document.getElementById('application-form-overlay');
    if (popup) {
        popup.style.display = 'none';
    }
    if (overlay) {
        overlay.classList.remove('active');
    }
}

// Функция для обработки отправки формы
async function handleFormSubmit(event) {
    event.preventDefault();
    
    if (!DOCTOR_ID) {
        showFormMessage('Ошибка: ID врача не найден', 'error');
        return;
    }
    
    const dateStr = document.getElementById('form-date').value;
    const timeStr = document.getElementById('form-time').value;
    const type = document.getElementById('form-type').value;
    
    if (!type) {
        showFormMessage('Пожалуйста, выберите тип донации', 'error');
        return;
    }
    
    if (!timeStr) {
        showFormMessage('Пожалуйста, выберите время', 'error');
        return;
    }
    
    // Парсим час и минуты из времени (формат "HH:MM")
    const [hour, minutes] = timeStr.split(':').map(num => parseInt(num));
    
    try {
        // Получаем place_id через API
        const doctorResponse = await fetch(`/doctors/${DOCTOR_ID}`);
        if (!doctorResponse.ok) {
            throw new Error('Не удалось получить данные врача');
        }
        const doctorData = await doctorResponse.json();
        const placeId = doctorData.place_id;
        
        // Преобразуем дату и время в ISO формат
        // date должно быть в полночь UTC выбранной даты (чтобы при извлечении даты получалась правильная дата)
        // time - UTC время, соответствующее выбранному Moscow времени
        const isoDate = parseDateToISO(dateStr, 0, 0); // Дата в полночь UTC
        const isoTime = parseDateToISO(dateStr, hour, minutes); // Время в UTC, соответствующее Moscow времени
        
        // Логирование для отладки
        console.log('Creating application:', {
            dateStr,
            timeStr,
            hour,
            minutes,
            isoDate,
            isoTime
        });
        
        // Формируем данные для отправки
        const applicationData = {
            place_id: placeId,
            status: "open",
            date: isoDate,
            time: isoTime,
            type: type
        };
        
        // Отправляем POST запрос
        const response = await fetch('/applications/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(applicationData)
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Ошибка при создании заявки' }));
            throw new Error(errorData.detail || 'Ошибка при создании заявки');
        }
        
        const result = await response.json();
        showFormMessage('Заявка успешно создана!', 'success');
        
        // Обновляем календарь для отображения нового слота
        // Парсим дату из формата DD.MM.YYYY в Date объект
        const [day, month, year] = dateStr.split('.');
        const applicationDate = new Date(year, month - 1, day);
        await loadAndRenderApplications(applicationDate);
        
        // Закрываем форму через 2 секунды после успешного создания
        setTimeout(() => {
            closeApplicationForm();
        }, 2000);
        
    } catch (error) {
        console.error('Ошибка при создании заявки:', error);
        showFormMessage(error.message || 'Ошибка при создании заявки', 'error');
    }
}

// Функция для отображения сообщений в форме
function showFormMessage(message, type) {
    const messageDiv = document.getElementById('form-message');
    if (messageDiv) {
        messageDiv.textContent = message;
        messageDiv.className = `form-message ${type}`;
        messageDiv.style.display = 'block';
    }
}

// Инициализация формы создания заявки
function initApplicationForm() {
    const form = document.getElementById('application-form');
    const closeButton = document.getElementById('close-form');
    const popup = document.getElementById('application-form-popup');
    
    if (form) {
        form.addEventListener('submit', handleFormSubmit);
    }
    
    if (closeButton) {
        closeButton.addEventListener('click', closeApplicationForm);
    }
    
    // Закрытие формы при клике на overlay
    const overlay = document.getElementById('application-form-overlay');
    if (overlay) {
        overlay.addEventListener('click', function() {
            closeApplicationForm();
        });
    }
    
    // Закрытие формы по клавише Escape
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && popup && popup.style.display === 'block') {
            closeApplicationForm();
        }
    });
}
