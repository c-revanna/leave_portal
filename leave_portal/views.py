"""
author: crevanna (Chandanasmitha Revanna)
"""
from django.shortcuts import render
from django.http import HttpResponse
from django.template import loader
from .models import Leaves_db, Calender, Managers, Teams, Username_password
import datetime
import json
import re
from .sendmail import send_email
from decimal import Decimal


def leave_portal(request):
        template = loader.get_template('auth.html')
        return HttpResponse(template.render({}, request))

def home(request):
        name = "admin"
        password = "lpadminpass"
        template = loader.get_template('display_msg.html')
        emps = []
        try:
                (username, passwd) = (request.POST["name"], request.POST["pass"])
        except Exception:
                return HttpResponse(template.render({"msg": "PLease provide Username and Password", "href_add": ".", "link_add": "Auth page"}, request))
        if username == "crevanna":
                breakpoint()
        if username == name and passwd == password:
                template = loader.get_template('admin_page.html')
                return HttpResponse(template.render({}, request))
        elif username != name:
                try:
                        info = Username_password.objects.get(username=request.POST["name"])
                        if info.password != passwd:
                                return HttpResponse(template.render({"msg": "Sorry! Your leave portal password is incorrect", "href_add": "/leave_portal/username_password", "link_add": "Password_update_page"}, request))
                except Exception:
                        return HttpResponse(template.render({"msg": "Your leave portal password is not updated plesae update or contact leave portal admin", "href_add": "/leave_portal/username_password", "link_add": "password_update_page"}, request))

        try:
                mymember = Leaves_db.objects.get(name=request.POST["name"])
        except Exception:
                return HttpResponse(template.render({"msg": "Your record is not created with this username, Please contact leave portal admin.", "href_add": ".", "link_add": "Auth page"}, request))
        template = loader.get_template('details.html')
        context = {'mymember': mymember}
        return HttpResponse(template.render(context, request))

def username_password(request):
        template = loader.get_template('update_password.html')
        return HttpResponse(template.render({}, request))

def update_password(request):
        username = ''
        password = ''
        info = ''
        template = loader.get_template('display_msg.html')
        try:
                username = request.POST["name"]
                password = request.POST["pass"]
        except Exception:
                return HttpResponse(template.render({"msg": "please provide Username and Password properly.", "href_add": "", "link_add": ""}, request))
        if username and password:

                try:
                        info = Username_password.objects.get(username=request.POST["name"])
                        if info.password == password:
                                return HttpResponse(template.render({"msg": "Given password is already updated for the given username", "href_add": "/leave_portal", "link_add": "Home page"}, request))
                        else:
                                info.password = password
                                info.save()
                                return HttpResponse(template.render({"msg": "New password is updated successfully.", "href_add": "/leave_portal", "link_add": "Home page"}, request))
                except Exception:
                        mymem = Username_password(username=username, password=password)
                        mymem.save()
                        return HttpResponse(template.render({"msg": "Given password is updated successfully.", "href_add": "/leave_portal", "link_add": "Home page"}, request))

        else:
                return HttpResponse(template.render({"msg": "please provide Username and Password properly.", "href_add": "/leave_portal/username_password/", "link_add": "Password update page"}, request))

def new_request(request, name):
        mymember = Leaves_db.objects.get(name=name)
        cal_obj = Calender.objects.all().values()
        holiday_dates = []
        calobj = []
        current_year = datetime.datetime.now().year
        for i in cal_obj:
                year = re.match("(.*)-.*-.*", i.get("date", None)).group(1)
                if year == str(current_year):
                        holiday_dates.append(i.get("date", None))
                        calobj.append(i)
        template = loader.get_template('new_request.html')
        context = {'mymember': mymember, 'cal_obj': calobj, 'holiday_dates': ' '.join(holiday_dates)}
        return HttpResponse(template.render(context, request))

def addrecord(request, name):
        request_type = request.POST["request_type"]
        reason = request.POST["reason"]
        real_name = Leaves_db.objects.get(name=name).real_name
        mymember = Leaves_db.objects.get(name=name)
        from_date = datetime.datetime.strptime(request.POST['fdate'],  '%Y-%m-%d')
        to_date = datetime.datetime.strptime(request.POST['tdate'],  '%Y-%m-%d')
        holiday_dates = []
        number_of_days = 0
        # exclude saturday, sunday and calender holidays while counting leaves.
        for i in Calender.objects.all().values():
                holiday_dates.append(i.get("date", None))
        num_of_days = (to_date - from_date).days +1
        if num_of_days <= 0:
                return HttpResponse(f"<h1>You are requested for {num_of_days}days {request_type}. Please select proper dates</h1>", status=401)
        for day_number in range(num_of_days):
                day = (from_date + datetime.timedelta(days = day_number))
                if  not(day.strftime('%A') in ["Saturday", "Sunday"] or str(day.date()) in holiday_dates):
                        number_of_days = number_of_days + 1
        if number_of_days == 1:
                try:
                        day_status = request.POST["full_day/half_day"]
                except Exception:
                        day_status = "full_day"
                if day_status == "half_day":
                        number_of_days = 0.5
        if request_type == "Leaves":
                mymember.num_of_leaves_taken = float(mymember.num_of_leaves_taken) + float(number_of_days)
                mymember.num_of_leaves_remaining = float(mymember.num_of_leaves_remaining) - float(number_of_days)
                mymember.details.append({"from_date": str(from_date.date()), "to_date": str(to_date.date()), "num_of_days": number_of_days, "reason": request.POST["reason"]})
                days = f"{number_of_days} day" if number_of_days <= 1 else f"{number_of_days} days"
                sub = f"Leave update of {real_name}"
                if float(mymember.num_of_leaves_taken) > float(mymember.total_leaves):
                        template = loader.get_template('leave_cancelation.html')
                        msg = f"{real_name}'s requested leave for {days} ({str(from_date.date())} to {str(to_date.date())}) has been rejected because of the insufficient leaves."
                        context = {'mymember': mymember, "num_of_days": days}
                else:
                        mymember.save()
                        template = loader.get_template('leave_confirmation.html')
                        msg = f"{real_name}'s leave request for {days} is approved. from ({str(from_date.date())} to {str(to_date.date())})"
                        context = {'mymember': mymember, 'msg': f"Your {days} Leave is Approved"}
                manager_id = get_manager(mymember)
                send_email([manager_id, "{}@synaptics.com".format(name)], "{}@synaptics.com".format(name), sub, msg)
                return HttpResponse(template.render(context, request))
        elif request_type == "WFH":
                mymember.wfh_info.append({"from_date": str(from_date.date()), "to_date": str(to_date.date()), "num_of_days": number_of_days, "reason": reason})
                mymember.save()
                days = f"{number_of_days} day" if num_of_days <= 1 else f"{number_of_days} days"
                sub = f"WFH  update of {real_name}"
                msg = f"{real_name}'s WFH request for {days} is approved. from ({str(from_date.date())} to {str(to_date.date())}) for a reason {reason}"
                manager_id = get_manager(mymember)
                send_email([manager_id, "{}@synaptics.com".format(name)], "{}@synaptics.com".format(name), sub, msg)
                template = loader.get_template('leave_confirmation.html')
                context = {'mymember': mymember, 'msg': f"Your {days} WFH is Approved"}
                return HttpResponse(template.render(context, request))
        elif request_type == "Comp off":
                mymember.comp_off_info.append({"from_date": str(from_date.date()), "to_date": str(to_date.date()), "num_of_days": number_of_days, "reason": reason})
                mymember.save()
                days = f"{number_of_days} day" if number_of_days <= 1 else f"{number_of_days} days"
                sub = f"Comp off update of {real_name}"
                msg = f"{real_name}'s Comp off request for {days} is approved. from ({str(from_date.date())} to {str(to_date.date())}) for a reason {reason}"
                manager_id = get_manager(mymember)
                send_email([manager_id, "{}@synaptics.com".format(name)], "{}@synaptics.com".format(name), sub, msg)
                template = loader.get_template('leave_confirmation.html')
                context = {'mymember': mymember, 'msg': f"Your {days} Comp off is Approved"}
                return HttpResponse(template.render(context, request))
        elif request_type == "Temperary ID":
                mymember.temp_id_info.append({"from_date": str(from_date.date()), "to_date": str(to_date.date()), "num_of_days": number_of_days, "reason": reason})
                mymember.save()
                days = f"{number_of_days} day" if number_of_days <= 1 else f"{number_of_days} days"
                sub = f"Temp ID update of {real_name}"
                msg = f"{real_name}'s Temp ID request for {days} is approved. from ({str(from_date.date())} to {str(to_date.date())}) for a reason {reason} to a reason {reason}"
                manager_id = get_manager(mymember)
                send_email([manager_id, "{}@synaptics.com".format(name)], "{}@synaptics.com".format(name), sub, msg)
                template = loader.get_template('leave_confirmation.html')
                context = {'mymember': mymember, 'msg': f"Your {days} Temperary ID is Approved"}
                return HttpResponse(template.render(context, request))


def add_wfh_info(request, name):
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
        mymember.wfh_info.append({"from_date": str(from_date.date()), "to_date": str(to_date.date()), "num_of_days": number_of_days})
        mymember.save()
        days = f"{num_of_days} day" if num_of_days <= 1 else f"{num_of_days} days"
        sub = f"Leave update of {name}"
        msg = f"{name}'s WFH request for {days} is approved. from ({str(from_date.date())} to {str(to_date.date())})"
        manager_id = get_manager(mymember)
        send_email([manager_id, "{}@synaptics.com".format(name)], "{}@synaptics.com".format(name), sub, msg)
        template = loader.get_template('leave_confirmation.html')
        context = {'mymember': mymember, 'msg': f"Your {days} WFH is Approved"}
        return HttpResponse(template.render(context, request))

def home_page(request, name):
        mymember = Leaves_db.objects.get(name=name)
        mymember.num_of_leaves_remaining = float(mymember.total_leaves - mymember.num_of_leaves_taken)
        template = loader.get_template('details.html')
        context = {'mymember': mymember}
        return HttpResponse(template.render(context, request))

def admin_page(request):
        template = loader.get_template('admin_page.html')
        return HttpResponse(template.render({}, request))


def requests_history(request, name):
        current_year = datetime.datetime.now().year
        details = Leaves_db.objects.get(name=name)
        for detail_type in ["details", "wfh_info", "comp_off_info", "temp_id_info"]:
                datas = details.__getattribute__(detail_type)
                information = []
                for data in datas:
                        try:
                                year = re.match("(.*)-.*-.*", data.get("from_date", None)).group(1)
                        except Exception:
                                year  = None
                        if year == str(current_year):
                                information.append(data)
                details.__setattr__(detail_type, information)
        template = loader.get_template('requests_history.html')
        context = {'mymember': details}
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
        real_name = request.POST["rname"]
        taken = request.POST["taken"]
        total = request.POST["total"]
        remaining = float(total) - float(taken)
        wfh_info = []
        comp_off = []
        temp_id = []
        details = [{'from_date': None, 'to_date': None, 'num_of_days': taken, 'reason': 'previous data'}] if float(taken) >= 1 else []
        team = request.POST["team_name"]
        manager = request.POST["manager_name"]
        emp_obj = Leaves_db(name=name, real_name=real_name, num_of_leaves_taken=taken, num_of_leaves_remaining=remaining, total_leaves=total, details=details, team=team, manager=manager, wfh_info=wfh_info, comp_off_info=comp_off, temp_id_info=temp_id)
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
        mymember.num_of_leaves_taken = mymember.num_of_leaves_taken - Decimal(num_of_days)
        mymember.num_of_leaves_remaining = mymember.num_of_leaves_remaining + Decimal(num_of_days)
        mymember.save()
        days = f"{num_of_days} day" if Decimal(num_of_days) <= 1 else f"{num_of_days} days"
        msg = f"Leave request of {name} for {days} ({from_date} to {to_date}) has been canceled."
        manager_id = get_manager(mymember)
        send_email([manager_id, "{}@synaptics.com".format(name)], "{}@synaptics.com".format(name), sub, msg)
        template = loader.get_template("display_msg.html")
        return HttpResponse(template.render({"msg": msg, "href_add": "/leave_portal/admin_page", "link_add": "Admins home page"}, request))
# _________________________________________________________________________


def fetch_details(request):
        managers_obj = Managers.objects.all()
        teams_obj = Teams.objects.all()
        template = loader.get_template('Fetch_details.html')
        context = {"managers_obj": managers_obj, "teams_obj": teams_obj, "records": ["Leaves", "WFH"]}
        return HttpResponse(template.render(context, request))


def fetching_details(request, obj=''):
        fdate, tdate = None, None
        recordname = "Leaves"
        msg = ''
        if obj:
                try:
                        fdate = datetime.datetime.strptime(request.POST["fdate"], '%Y-%m-%d').date()
                except Exception:
                        fdate = fdate
                try:
                        tdate = datetime.datetime.strptime(request.POST["tdate"], '%Y-%m-%d').date()
                except Exception:
                        tdate = tdate
                manager_name, team_name, recordname = obj.split("__")
        else:
                recordname = request.POST["record_name"] if request.POST["record_name"] else "Leaves"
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
                elif not team_name and not manager_name:
                        emps.append(emp_obj)
        if fdate and not tdate:
                tdate = datetime.datetime.strptime(datetime.datetime.now().strftime("%y-%m-%d"), '%y-%m-%d').date()
        employs = []
        nt_match_details = []
        if recordname == "Consolidated_details":
                for record_name in ["Leaves", "WFH", "Comp_off", "Temporary_ID"]:
                        nt_match_details = []
                        if fdate and tdate:
                                for i in range(len(emps)):
                                        det = []
                                        match = False
                                        num_of_leaves = 0
                                        if record_name == "Leaves":
                                                emp_det = emps[i].details
                                        elif record_name == "WFH":
                                                emp_det = emps[i].wfh_info
                                        elif record_name == "Comp_off":
                                                emp_det = emps[i].comp_off_info
                                        elif record_name == "Temporary_ID":
                                                emp_det = emps[i].temp_id_info
                                        for detail in emp_det:
                                                proper_leaves = []
                                                num_ofdays = 0
                                                from_date = detail.get("from_date") if detail.get("from_date") else "1111-11-11"
                                                to_date = detail.get("to_date") if detail.get("to_date") else "1111-11-11"
                                                if from_date and to_date:
                                                        sdate = datetime.datetime.strptime(from_date, '%Y-%m-%d').date()
                                                        edate = datetime.datetime.strptime(to_date, '%Y-%m-%d').date()
                                                        leaves_data = [(sdate + datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range((edate - sdate).days + 1)]
                                                        data = [(fdate + datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range((tdate - fdate).days + 1)]
                                                for dates in leaves_data:
                                                        if fdate <= datetime.datetime.strptime(dates, '%Y-%m-%d').date() <= tdate :
                                                                proper_leaves.append(dates)
                                                                num_ofdays = num_ofdays + 1
                                                                num_of_leaves = num_of_leaves + 1
                                                                match = True
                                                if proper_leaves:
                                                        det.append({"from_date": proper_leaves[0], "to_date": proper_leaves[-1], "num_of_days": detail.get("num_of_days", None), "reason": detail.get("reason", None)})

                                        if record_name == "Leaves":
                                                emps[i].details = det
                                        elif record_name == "WFH":
                                                emps[i].wfh_info = det
                                        elif record_name == "Comp_off":
                                                emps[i].comp_off_info = det
                                        elif record_name == "Temporary_ID":
                                                emps[i].temp_id_info = det
                                        emps[i].num_of_leaves_taken = num_of_leaves
                                        if not match:
                                                nt_match_details.append(emps[i])
                        
                        empss = [x for x in emps if x not in nt_match_details]
                        cn = "Total"
                        for emp_details in empss:
                            info = []
                            det = []
                            total_availed_leaves = 0
                            if record_name == "Leaves":
                                emp_det = emp_details.details
                                cn = "Total Leaves Taken"
                            elif record_name == "WFH":
                                emp_det = emp_details.wfh_info
                                cn = "Total WFH Taken"
                            elif record_name == "Comp_off":
                                emp_det = emp_details.comp_off_info
                                cn = "Total Comp offs"
                            elif record_name == "Temporary_ID":
                                emp_det = emp_details.temp_id_info
                                cn = "Total Temp IDs taken"
                            for details in emp_det:
                                total_availed_leaves = total_availed_leaves + float(details.get("num_of_days"))
                                from_date = details.get("from_date") if details.get("from_date") else ""
                                to_date = details.get("to_date") if details.get("to_date") else ""
                                holiday_dates = []
                                for i in Calender.objects.all().values():
                                        holiday_dates.append(i.get("date", None))
                                if from_date and to_date:
                                        sdate = datetime.datetime.strptime(from_date, '%Y-%m-%d').date()
                                        edate = datetime.datetime.strptime(to_date, '%Y-%m-%d').date()
                                        det.extend([(sdate + datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range((edate - sdate).days + 1)])
                                        num_of_days = (datetime.datetime.strptime(to_date,  '%Y-%m-%d') - datetime.datetime.strptime(from_date,  '%Y-%m-%d')).days + 1
                                        for day_number in range(num_of_days):
                                                day = (datetime.datetime.strptime(from_date,  '%Y-%m-%d') + datetime.timedelta(days = day_number))
                                                if  not(day.strftime('%A') in ["Saturday", "Sunday"] or str(day.date()) in holiday_dates):
                                                        info.append(day.strftime("%Y-%m-%d"))
                            if record_name == "Leaves":
                                if info:
                                     emp_details.Leaves_info = ",".join(info)
                                     emp_details.T_Leaves_C = len(info)
                                else:
                                    emp_details.Leaves_info = "NA"
                                    emp_details.T_Leaves_C = total_availed_leaves
                            elif record_name == "WFH":
                                # emp_details.T_WFH_C = total_availed_leaves
                                if info:
                                     emp_details.WFH_info = ",".join(info)
                                     emp_details.T_WFH_C = len(info)
                                else:
                                    emp_details.WFH_info = "NA"
                                    emp_details.T_WFH_C = total_availed_leaves
                            elif record_name == "Comp_off":
                                # emp_details.T_Comp_off_C = total_availed_leaves
                                if info:
                                     emp_details.Comp_off_info = ",".join(info)
                                     emp_details.T_Comp_off_C = len(info)
                                else:
                                    emp_details.Comp_off_info = "NA"
                                    emp_details.T_Comp_off_C = total_availed_leaves
                            elif record_name == "Temporary_ID":
                                # emp_details.T_Temperary_ID_C = total_availed_leaves
                                if info:
                                     emp_details.Temperary_ID_info = ",".join(info)
                                     emp_details.T_Temperary_ID_C = len(info)
                                else:
                                    emp_details.Temperary_ID_info = "NA"
                                    emp_details.T_Temperary_ID_C = total_availed_leaves
                        if fdate and tdate:
                                for emp in empss:
                                        if emp not in employs:
                                                employs.append(emp)
                if fdate and tdate:
                        msg = msg + f" from {fdate} to {tdate}"
                        emps = employs
                template = loader.get_template('display_employs_consolidated_details.html')
                message = f"data filtered {msg}" if msg else ''
                context = {"emps_obj": emps, "m_t_r_names": f'{manager_name}__{team_name}__{recordname}', "filter": fdate, "msg": message, "record_name": "Consolidated Details"}
                return HttpResponse(template.render(context, request))

        else:
                record_name = recordname

                if fdate and tdate:
                        for i in range(len(emps)):
                                det = []
                                match = False
                                num_of_leaves = 0
                                if record_name == "Leaves":
                                        emp_det = emps[i].details
                                elif record_name == "WFH":
                                        emp_det = emps[i].wfh_info
                                elif record_name == "Comp_off":
                                        emp_det = emps[i].comp_off_info
                                elif record_name == "Temporary_ID":
                                        emp_det = emps[i].temp_id_info
                                for detail in emp_det:
                                        proper_leaves = []
                                        num_ofdays = 0
                                        from_date = detail.get("from_date") if detail.get("from_date") else "1111-11-11"
                                        to_date = detail.get("to_date") if detail.get("to_date") else "1111-11-11"
                                        if from_date and to_date:
                                                sdate = datetime.datetime.strptime(from_date, '%Y-%m-%d').date()
                                                edate = datetime.datetime.strptime(to_date, '%Y-%m-%d').date()
                                                leaves_data = [(sdate + datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range((edate - sdate).days + 1)]
                                                data = [(fdate + datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range((tdate - fdate).days + 1)]
                                        for dates in leaves_data:
                                                if fdate <= datetime.datetime.strptime(dates, '%Y-%m-%d').date() <= tdate :
                                                        proper_leaves.append(dates)
                                                        num_ofdays = num_ofdays + 1
                                                        num_of_leaves = num_of_leaves + 1
                                                        match = True
                                        if proper_leaves:
                                                det.append({"from_date": proper_leaves[0], "to_date": proper_leaves[-1], "num_of_days": detail.get("num_of_days", None), "reason": detail.get("reason", None)})

                                if record_name == "Leaves":
                                        emps[i].details = det
                                elif record_name == "WFH":
                                        emps[i].wfh_info = det
                                elif record_name == "Comp_off":
                                        emps[i].comp_off_info = det
                                elif record_name == "Temporary_ID":
                                        emps[i].temp_id_info = det
                                emps[i].num_of_leaves_taken = num_of_leaves
                                if not match:
                                        nt_match_details.append(emps[i])
                        msg = msg + f" from {fdate} to {tdate}"
                emps = [x for x in emps if x not in nt_match_details]
                cn = "Total"
                for emp_details in emps:
                    info = []
                    det = []
                    total_availed_leaves = 0
                    if record_name == "Leaves":
                        emp_det = emp_details.details
                        cn = "Total Leaves Taken"
                    elif record_name == "WFH":
                        emp_det = emp_details.wfh_info
                        cn = "Total WFH Taken"
                    elif record_name == "Comp_off":
                        emp_det = emp_details.comp_off_info
                        cn = "Total Comp offs"
                    elif record_name == "Temporary_ID":
                        emp_det = emp_details.temp_id_info
                        cn = "Total Temp IDs taken"
                    for details in emp_det:
                        total_availed_leaves = total_availed_leaves + Decimal(details.get("num_of_days"))
                        from_date = details.get("from_date") if details.get("from_date") else ""
                        to_date = details.get("to_date") if details.get("to_date") else ""
                        holiday_dates = []
                        for i in Calender.objects.all().values():
                                holiday_dates.append(i.get("date", None))
                        if from_date and to_date:
                                sdate = datetime.datetime.strptime(from_date, '%Y-%m-%d').date()
                                edate = datetime.datetime.strptime(to_date, '%Y-%m-%d').date()
                                det.extend([(sdate + datetime.timedelta(days=i)).strftime("%Y-%m-%d") for i in range((edate - sdate).days + 1)])
                                num_of_days = (datetime.datetime.strptime(to_date,  '%Y-%m-%d') - datetime.datetime.strptime(from_date,  '%Y-%m-%d')).days + 1
                                for day_number in range(num_of_days):
                                        day = (datetime.datetime.strptime(from_date,  '%Y-%m-%d') + datetime.timedelta(days = day_number))
                                        if  not(day.strftime('%A') in ["Saturday", "Sunday"] or str(day.date()) in holiday_dates):
                                                info.append(day.strftime("%Y-%m-%d"))
                    if info:
                        emp_details.total_availed_leaves = len(info)
                        emp_details.info = ",".join(info)
                    else:
                        emp_details.total_availed_leaves = total_availed_leaves
                        emp_details.info = "NA"
        template = loader.get_template('display_employs_leave_details.html')
        message = f"data filtered {msg}" if msg else ''
        context = {"emps_obj": emps, "m_t_r_names": f'{manager_name}__{team_name}__{record_name}', "cn": cn, "filter": fdate, "msg": message, "record_name": f"{record_name} Details"}
        return HttpResponse(template.render(context, request))

def get_manager(mymember):
        manager_name = mymember.manager
        for man_obj in Managers.objects.all():
                if manager_name == man_obj.name:
                        manager_id = man_obj.email_ID
                        break
        return manager_id

def apply_wfh(request, name):
        mymember = Leaves_db.objects.get(name=name)
        template = loader.get_template('wfh_apply.html')
        return HttpResponse(template.render({"mymember":mymember}, request))
