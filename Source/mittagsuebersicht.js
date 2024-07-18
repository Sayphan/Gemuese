function showContent(day) {
    const contents = document.getElementsByClassName('content');
    const buttons = document.getElementsByClassName('dayButtons');

    for (let i = 0; i < contents.length; i++) {
        contents[i].style.display = 'none';
        buttons[i].style.backgroundColor = '';
    }
    document.getElementById(day).style.display = 'block';
    document.getElementById(`${day}Button`).style.backgroundColor = '#cf003d';
}

window.onload = function() {
    const days = ['sonntag', 'montag', 'dienstag', 'mittwoch', 'donnerstag', 'freitag', 'samstag'];
    const today = new Date().getDay();
    const currentDay = days[today];
    showContent(currentDay);
}