"""
author: crevanna (Chandanasmitha Revanna)
"""
from django.shortcuts import render
from django.http import HttpResponse
from django.template import loader
from .models import Leaves_db, Calender, Managers, Teams
import datetime
import json
from .sendmail import send_email


def leave_portal(request):
        template = loader.get_template('auth.html')
        return HttpResponse(template.render({}, request))

def home(request):
        # admin auth credentials open admin page if cred is matching else employs page.
        name = "admin"
        password = "lpadminpass"
        try:
                (username, passwd) = (request.POST["name"], request.POST["pass"])
                if username == name and passwd == password:
                        template = loader.get_template('admin_page.html')
                        return HttpResponse(template.render({}, request))
                try:
                        mymember = Leaves_db.objects.get(name=request.POST["name"])
                except Exception:
                        template = loader.get_template('display_msg.html')
                        return HttpResponse(template.render({"msg": "Username is incorrect", "href_add": ".", "link_add": "Auth page"}, request))
                template = loader.get_template('details.html')
                context = {'mymember': mymember}
                return HttpResponse(template.render(context, request))
        except Exception: 
                template = loader.get_template('display_msg.html')
                return HttpResponse(template.render({"msg": "Username and Password is incorrect", "href_add": ".", "link_add": "Auth page"}, request))
def new_request(request, name):
        mymember = Leaves_db.objects.get(name=name)
        cal_obj = Calender.objects.all().values()
        holiday_dates = []
        for i in Calender.objects.all().values():
                holiday_dates.append(i.get("date", None))
        template = loader.get_template('new_request.html')
        context = {'mymember': mymember, 'cal_obj': cal_obj, 'holiday_dates': ' '.join(holiday_dates)}
        return HttpResponse(template.render(context, request))

def addrecord(request, name):
        #todo include only if its nt holiday and saturday sunday
        mymember = Leaves_db.objects.get(name=name)
        from_date = datetime.datetime.strptime(request.POST['fdate'],  '%Y-%m-%d')
        to_date = datetime.datetime.strptime(request.POST['tdate'],  '%Y-%m-%d')
        holiday_dates = []
        number_of_days = 0
        # exclude saturday, sunday and calender holidays while counting leaves.
        for i in Calender.objects.all().values():
                holiday_dates.append(i.get("date", None))
        num_of_days = (to_date - from_date).days +1
        for day_number in range(num_of_days):
                day = (from_date + datetime.timedelta(days = day_number))
                if  not(day.strftime('%A') in ["Saturday", "Sunday"] or str(day.date()) in holiday_dates):
                        number_of_days = number_of_days + 1
        mymember.num_of_leaves_taken = int(mymember.num_of_leaves_taken) + number_of_days
        mymember.num_of_leaves_remaining = int(mymember.num_of_leaves_remaining) - number_of_days
        mymember.details.append({"from_date": str(from_date.date()), "to_date": str(to_date.date()), "num_of_days": number_of_days, "reason": request.POST["reason"]})
        days = f"{num_of_days} day" if num_of_days <= 1 else f"{num_of_days} days"
        sub = f"Leave updateof {name}"
        if int(mymember.num_of_leaves_taken) > int(mymember.total_leaves):
                template = loader.get_template('leave_cancelation.html')
                msg = f"{name}'s requested leave for {days} ({str(from_date.date())} to {str(to_date.date())}) has been rejected because of the insufficient leaves."
        else:
                mymember.save()
                template = loader.get_template('leave_confirmation.html')
                msg = f"{name} will be off for {days} ({str(from_date.date())} to {str(to_date.date())})"
        context = {'mymember': mymember, "num_of_days": days}
        send_email(f"{name}@synaptics.com", "chandanasmitha.revanna@synaptics.com", sub, msg)
        return HttpResponse(template.render(context, request))

def home_page(request, name):
        mymember = Leaves_db.objects.get(name=name)
        mymember.num_of_leaves_remaining = int(mymember.total_leaves - mymember.num_of_leaves_taken)
        template = loader.get_template('details.html')
        context = {'mymember': mymember}
        return HttpResponse(template.render(context, request))

def admin_page(request):
        template = loader.get_template('admin_page.html')
        return HttpResponse(template.render({}, request))


def leaves_details(request, name):
        leave_details = Leaves_db.objects.get(name=name)
        template = loader.get_template('leaves_details.html')
        context = {'mymember': leave_details}
        return HttpResponse(template.render(context, request))


# ________________updating the calender only from admins__________
def update_calender(request):
        template = loader.get_template('update_calender.html')
        return HttpResponse(template.render({}, request))

def update_cal(request):
        holiday = request.POST["holiday"]
        day = request.POST["day"]
        date = str(datetime.datetime.strptime(request.POST["date"], '%Y-%m-%d').date())
        holiday_type = request.POST["holiday_type"]
        calender_obj = Calender(holiday=holiday, day=day, date=date, holiday_type=holiday_type)
        calender_obj.save()
        template = loader.get_template('calender_updated.html')
        return HttpResponse(template.render({}, request))
#_____________________________________________________________________


def display_calender(request):

        cal_obj = Calender.objects.all().values()
        template = loader.get_template('display_calender.html')
        context = {'cal_obj': cal_obj}
        return HttpResponse(template.render(context, request))


# __________________updating the employs details only form admins________________
def update_employ_details(request):
        managers_obj = Managers.objects.all()
        teams_obj = Teams.objects.all()
        template = loader.get_template('update_employs_details.html')
        return HttpResponse(template.render({"managers_obj": managers_obj, "teams_obj": teams_obj}, request))

def update_empdetail(request):
        name = request.POST["name"]
        taken = request.POST["taken"]
        total = request.POST["total"]
        remaining = int(total) - int(taken)
        details = [{'from_date': None, 'to_date': None, 'num_of_days': taken, 'reason': 'previous data'}] if int(taken) >= 1 else []
        team = request.POST["team_name"]
        manager = request.POST["manager_name"]
        emp_obj = Leaves_db(name=name, num_of_leaves_taken=taken, num_of_leaves_remaining=remaining, total_leaves=total, details=details, team=team, manager=manager)
        emp_obj.save()
        template = loader.get_template('display_msg.html')
        return HttpResponse(template.render({"msg": "Engineer details updated in the db.", "href_add": "/leave_portal/admin_page", "link_add": "Admins home page"}, request))
# __________________________________________________________________________


def managers_list(request):
        template = loader.get_template('managers_list.html')
        return HttpResponse(template.render({}, request))

def adding_manager(request):
        name = request.POST["name"]
        ID = request.POST["ID"]
        managers_obj = Managers.objects.all()
        managers_list = []
        for m_objs in managers_obj:
                managers_list.append(m_objs.name)
        if name in managers_list:
                msg = "Manager name already exists in the managers list"
        else:
                manager = Managers(name=name, email_ID=ID)
                manager.save()
                msg = "New manager added to the managers list"
        template = loader.get_template('managers_list_diplay.html')
        context = {"managers_obj": Managers.objects.all(), "msg": msg}
        return HttpResponse(template.render(context, request))

#________________________leave request cancel only from the manager/admins______________________
def request_cancel(request):
        template = loader.get_template('cancel_request.html')
        return HttpResponse(template.render({}, request))

def employ_name(request):
        name = request.POST["name"]
        leave_details = Leaves_db.objects.get(name=name)
        template = loader.get_template('request.html')
        context = {'mymember': leave_details}
        return HttpResponse(template.render(context, request))


def cancel_request(request, name):
        sub = f"Leave request cancelation for {name}"
        mymember = Leaves_db.objects.get(name=name)
        [from_date, to_date, num_of_days] = request.POST["details"].split(' / ')
        for i in range(len(mymember.details)):
                if mymember.details[i].get("from_date") == from_date and mymember.details[i].get("to_date") == to_date:
                        mymember.details.pop(i)
                        break
        mymember.num_of_leaves_taken = mymember.num_of_leaves_taken - int(num_of_days)
        mymember.num_of_leaves_remaining = mymember.num_of_leaves_remaining + int(num_of_days)
        mymember.save()
        days = f"{num_of_days} day" if int(num_of_days) <= 1 else f"{num_of_days} days"
        msg = f"Leave request for {days} ({from_date} to {to_date}) has been canceled."
        manager_id = get_manager(mymember)
        send_email([f"{name}@synaptics.com", manager_id], "chandanasmitha.revanna@synaptics.com", sub, msg)
        template = loader.get_template("display_msg.html")
        return HttpResponse(template.render({"msg": msg, "href_add": "/leave_portal/admin_page", "link_add": "Admins home page"}, request))
# _________________________________________________________________________


def fetch_details(request):
        managers_obj = Managers.objects.all()
        teams_obj = Teams.objects.all()
        template = loader.get_template('Fetch_details.html')
        context = {"managers_obj": managers_obj, "teams_obj": teams_obj}
        return HttpResponse(template.render(context, request))

def fetching_details(request, obj=''):
        date = None
        msg = ''
        if obj:
                try:
                        date = datetime.datetime.strptime(request.POST["date"], '%Y-%m-%d').date()
                except Exception:
                        date = date
                manager_name, team_name = obj.split("__")
        else:
                manager_name = request.POST["manager_name"]
                team_name = request.POST["team_name"]
        emps = []
        for emp_obj in Leaves_db.objects.all():
                if manager_name and team_name:
                        if emp_obj.manager == manager_name and emp_obj.team == team_name:
                                emps.append(emp_obj)
                                msg = f"for {manager_name}_{team_name}"
                elif manager_name:
                        if emp_obj.manager == manager_name:
                                emps.append(emp_obj)
                                msg = f"for {manager_name}"
                elif team_name:
                        if emp_obj.team == team_name:
                                emps.append(emp_obj)
                                msg = f"for {team_name}"
                elif not team_name and not team_name:
                        emps.append(emp_obj)
        nt_match_details = []
        if date:
                for i in range(len(emps)):
                        det = []
                        match = False
                        num_of_leaves = 0
                        for detail in emps[i].details:
                                from_date = detail.get("from_date") if detail.get("from_date") else "1111-11-11"
                                if date <= datetime.datetime.strptime(from_date, '%Y-%m-%d').date():
                                        det.append(detail)
                                        num_of_leaves = num_of_leaves + int(detail.get("num_of_days", 0))
                                        match = True
                        emps[i].details = det
                        emps[i].num_of_leaves_taken = num_of_leaves
                        if not match:
                                nt_match_details.append(emps[i])
                msg = msg + f" from {date}"
        emps = [x for x in emps if x not in nt_match_details]
        for emp_details in emps:
                total_availed_leaves = 0
                for details in emp_details.details:
                        total_availed_leaves = total_availed_leaves + int(details.get("num_of_days"))
                emp_details.total_availed_leaves = total_availed_leaves
        template = loader.get_template('display_employs_leave_details.html')
        message = f"data filtered {msg}" if msg else ''
        context = {"emps_obj": emps, "m_t_names": f'{manager_name}__{team_name}', "filter": date, "msg": message}
        return HttpResponse(template.render(context, request))

def get_manager(mymember):
        manager_name = mymember.manager
        for man_obj in Managers.objects.all():
                if manager_name == man_obj.name:
                        manager_id = man_obj.email_ID
                        break
        return manager_id