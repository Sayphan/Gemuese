function showContent(day) {
    const contents = document.getElementsByClassName('content');
    for (let i = 0; i < contents.length; i++) {
        contents[i].style.display = 'none';
    }
    document.getElementById(day).style.display = 'block';
}

window.onload = function() {
    const days = ['sonntag', 'montag', 'dienstag', 'mittwoch', 'donnerstag', 'freitag', 'samstag'];
    const today = new Date().getDay();
    const currentDay = days[today];
    showContent(currentDay);
}