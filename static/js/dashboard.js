document.addEventListener('DOMContentLoaded', function () {
    var calendarEl = document.getElementById('calendar');
    var modal = document.getElementById('slotModal');
    var closeBtn = document.getElementsByClassName("close")[0];
    var form = document.getElementById('slotForm');
    var deleteBtn = document.getElementById('deleteBtn');

    // CSRF Token Helper
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    const csrftoken = getCookie('csrftoken');

    // Helper to parsing ISO string to components (Handling Timezone correctly)
    const parseISO = (isoString) => {
        let d = new Date(isoString);
        let year = d.getFullYear();
        let month = (d.getMonth() + 1).toString().padStart(2, '0');
        let day = d.getDate().toString().padStart(2, '0');
        let hours = d.getHours().toString().padStart(2, '0');
        let mins = d.getMinutes().toString().padStart(2, '0');

        return {
            date: `${year}-${month}-${day}`,
            time: `${hours}:${mins}`
        };
    };

    var calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'timeGridWeek',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
        },
        height: '100%',
        slotMinTime: '08:00:00',
        slotMaxTime: '22:00:00',
        selectable: true,
        editable: true,

        // Fetch events from API
        events: function (fetchInfo, successCallback, failureCallback) {
            fetch('/api/availability/')
                .then(response => response.json())
                .then(data => {
                    let events = data.map(item => {
                        let title = [];
                        if (item.allow_short_priority) title.push("P");
                        if (item.allow_short_free) title.push("F");
                        if (item.allow_full) title.push("Full");

                        let color = '#6366f1';
                        if (item.is_booked) {
                            color = '#ef4444'; // Red for booked
                            title = ["BUSIED"];
                        } else if (item.allow_full && !item.allow_short_priority) {
                            color = '#8b5cf6'; // Purple for Full Only
                        } else if (!item.allow_full && item.allow_short_priority) {
                            color = '#3b82f6'; // Blue for Short Only
                        }

                        return {
                            id: item.id,
                            title: title.join(', '),
                            start: item.start_time,
                            end: item.end_time,
                            backgroundColor: color,
                            extendedProps: item
                        };
                    });
                    successCallback(events);
                })
                .catch(error => failureCallback(error));
        },

        // Select to Create
        select: function (info) {
            resetForm();
            let start = parseISO(info.startStr);
            let end = parseISO(info.endStr);

            document.getElementById('slotDate').value = start.date;
            document.getElementById('slotStartTime').value = start.time;
            document.getElementById('slotEndTime').value = end.time;

            modal.style.display = "block";
        },

        // Click to Edit
        eventClick: function (info) {
            resetForm();
            let props = info.event.extendedProps;
            let start = parseISO(info.event.start);
            let end = parseISO(info.event.end);

            document.getElementById('slotId').value = info.event.id;

            document.getElementById('slotDate').value = start.date;
            document.getElementById('slotStartTime').value = start.time;
            document.getElementById('slotEndTime').value = end.time;

            // Set Radio
            if (props.allow_short_priority) {
                document.querySelector('input[name="shortType"][value="priority"]').checked = true;
            } else if (props.allow_short_free) {
                document.querySelector('input[name="shortType"][value="free"]').checked = true;
            } else {
                document.querySelector('input[name="shortType"][value="none"]').checked = true;
            }

            document.getElementById('allowFull').checked = props.allow_full;

            deleteBtn.style.display = 'block';
            modal.style.display = "block";
        }
    });

    calendar.render();

    // Duration Presets Logic
    document.querySelectorAll('.dur-btn').forEach(btn => {
        btn.onclick = function () {
            let startTime = document.getElementById('slotStartTime').value;
            if (!startTime) return;

            let minutes = parseInt(this.getAttribute('data-dur'));
            let [h, m] = startTime.split(':').map(Number);

            let date = new Date();
            date.setHours(h);
            date.setMinutes(m + minutes);

            let newH = date.getHours().toString().padStart(2, '0');
            let newM = date.getMinutes().toString().padStart(2, '0');

            document.getElementById('slotEndTime').value = `${newH}:${newM}`;
        };
    });

    // Modal Logic
    closeBtn.onclick = function () {
        modal.style.display = "none";
    }

    window.onclick = function (event) {
        if (event.target == modal) {
            modal.style.display = "none";
        }
    }

    function resetForm() {
        form.reset();
        document.getElementById('slotId').value = '';
        deleteBtn.style.display = 'none';
        document.querySelector('input[name="shortType"][value="priority"]').checked = true;
    }

    // Form Submit (Create/Update)
    form.onsubmit = function (e) {
        e.preventDefault();

        // Reconstruct ISO Strings (Handling Timezone correctly)
        let dateVal = document.getElementById('slotDate').value;
        let startVal = document.getElementById('slotStartTime').value;
        let endVal = document.getElementById('slotEndTime').value;

        // Construct Date objects from Local Input
        let dStart = new Date(`${dateVal}T${startVal}:00`);
        let dEnd = new Date(`${dateVal}T${endVal}:00`);

        // Send absolute ISO strings (UTC)
        let finalStart = dStart.toISOString();
        let finalEnd = dEnd.toISOString();

        let shortType = document.querySelector('input[name="shortType"]:checked').value;

        let slotId = document.getElementById('slotId').value;
        let data = {
            start_time: finalStart,
            end_time: finalEnd,
            allow_short_priority: shortType === 'priority',
            allow_short_free: shortType === 'free',
            allow_full: document.getElementById('allowFull').checked
        };

        let url = '/api/availability/';
        let method = 'POST';

        if (slotId) {
            url += slotId + '/';
            method = 'PUT';
        }

        fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify(data)
        })
            .then(async response => {
                if (response.ok) {
                    modal.style.display = "none";
                    calendar.refetchEvents();
                } else {
                    let errorData = await response.json();
                    let msg = 'Error saving slot';
                    // DRF returns errors usually as { "field": ["msg"], ... } or ["msg"]
                    if (Array.isArray(errorData)) {
                        msg = errorData[0];
                    } else {
                        // Check for non_field_errors which is where model validation usually goes
                        let possibleErr = errorData.non_field_errors || Object.values(errorData)[0];
                        if (Array.isArray(possibleErr)) msg = possibleErr[0];
                        else if (typeof possibleErr === 'string') msg = possibleErr;
                    }
                    alert(msg);
                }
            });
    }

    // Delete
    deleteBtn.onclick = function () {
        let slotId = document.getElementById('slotId').value;
        if (!confirm('Are you sure you want to delete this slot?')) return;

        fetch('/api/availability/' + slotId + '/', {
            method: 'DELETE',
            headers: {
                'X-CSRFToken': csrftoken
            }
        })
            .then(response => {
                if (response.ok) {
                    modal.style.display = "none";
                    calendar.refetchEvents();
                } else {
                    alert('Error deleting slot');
                }
            });
    }
});
