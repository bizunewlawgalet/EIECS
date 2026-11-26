from django.contrib import admin
from django.urls import path
from checker.views import (
    home_view, 
    checker_view, 
    country_compare_view,
    tvet_directory_view,
    report_complaint_view,
    job_board_view, 
    job_detail_view,
    messages_view,
    pre_departure_view,
    contract_checklist_view,
    agency_portal_view, 
    admin_dashboard_view,
    api_check_requirements,
    api_catalog_summary
)
from accounts.views import (
    login_view,
    register_view,
    logout_view,
    profile_view
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('checker/', checker_view, name='checker'),
    path('compare/', country_compare_view, name='compare'),
    path('tvet/', tvet_directory_view, name='tvet'),
    path('report/', report_complaint_view, name='report'),
    path('jobs/', job_board_view, name='jobs'),
    path('jobs/<int:job_id>/', job_detail_view, name='job_detail'),
    path('messages/', messages_view, name='messages'),
    path('pre-departure/', pre_departure_view, name='pre_departure'),
    path('contract-checklist/', contract_checklist_view, name='contract_checklist'),
    path('agencies/', agency_portal_view, name='agencies'),
    path('dashboard/', admin_dashboard_view, name='dashboard'),

    # Authentication & Profile
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),

    # REST APIs
    path('api/check-requirements/', api_check_requirements, name='api_check_requirements'),
    path('api/catalog/', api_catalog_summary, name='api_catalog_summary'),
]
