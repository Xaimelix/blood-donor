let baseurl = 'http://localhost';

// Получить список всех мест
fetch(baseurl + '/places', {
    method: 'GET',
})
  .then(response => response.json())
  .then(data => console.log('Места:', data))
  .catch(error => console.error('Ошибка:', error));

// Получить одно место по id = 1
fetch(baseurl + '/place/1', {
    method: 'GET',
})
  .then(response => response.json())
  .then(data => console.log('Место 1:', data))
  .catch(error => console.error('Ошибка:', error));

// Пример POST-запроса на создание заявки для донора
fetch(baseurl + '/applications-to-donors', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        // здесь ваши данные для создания заявки
        donor_id: 123,
        application_data: {}
    })
})
  .then(response => response.json())
  .then(data => console.log('Ответ на POST:', data))
  .catch(error => console.error('Ошибка:', error));