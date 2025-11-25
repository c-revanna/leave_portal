from django.urls import path
from . import views

urlpatterns = [
            path('leave_calender', views.display_calender, name="leave_calender"),
            path('leave_portal/', views.leave_portal, name='leave_portal'),
            path('leave_portal/username_password/', views.username_password, name='username_password'),
            path('leave_portal/update_password/', views.update_password, name='update_password'),
            path('leave_portal/update_calender', views.update_calender, name="update_calender"),
            path('leave_portal/update_calender/update_cal', views.update_cal, name="update_cal"),
            path('leave_portal/home', views.home, name='home'),
            path('leave_portal/home_page/<str:name>', views.home_page, name='home_page'),
            path('leave_portal/admin_page', views.admin_page, name="admin_page"),
            path('leave_portal/new_request/<str:name>', views.new_request, name="new_request"),
            path('leave_portal/new_request/addrecord/<str:name>', views.addrecord, name="addrecord"),
            path('leave_portal/requests_history/<str:name>', views.requests_history, name="requests_history"),
            path('leave_portal/update_calender/leave_calender', views.display_calender, name="leave_calender"),
            path('leave_portal/update_employs_details', views.update_employ_details, name="update_employs_details"),
            path('leave_portal/update_employs_details/update_empdetails', views.update_empdetail, name="update_empdetails"),
            path('leave_portal/request_cancel', views.request_cancel, name="request_cancel"),
            path('leave_portal/request_cancel/employ_name', views.employ_name, name="employ_name"),
            path('leave_portal/request_cancel/request_cancel/cancel_request/<str:name>', views.cancel_request, name="cancel_request"),
            path('leave_portal/managers_list', views.managers_list, name="managers_list"),
            path('leave_portal/managers_list/adding_new_manager', views.adding_manager, name="adding_new_manager"),
            path('leave_portal/fetch_details', views.fetch_details, name="fetch_details"),
            path('leave_portal/fetch_details/fetching_details', views.fetching_details, name="fetching_details"),
            path('leave_portal/fetch_details/<str:obj>', views.fetching_details, name="fetching_details"),
            path('leave_portal/apply_wfh/<str:name>', views.apply_wfh, name="apply_wfh"),
            path('leave_portal/apply_wfh/addrecord/<str:name>', views.add_wfh_info, name="add_wfh_info"),

     ]
            
