import {Injectable, inject} from '@angular/core';
import {Router, UrlTree} from '@angular/router';

@Injectable({
  providedIn: 'root'
})
export class RoutingService {
  private router = inject(Router);

  // Contact
  getContactUrl(): UrlTree {
    return this.router.createUrlTree(['/contact']);
  }

  navigateToContact(): Promise<boolean> {
    return this.router.navigateByUrl(this.getContactUrl());
  }

  // FAQ
  getFaqUrl(): UrlTree {
    return this.router.createUrlTree(['/faq']);
  }

  navigateToFaq(): Promise<boolean> {
    return this.router.navigateByUrl(this.getFaqUrl());
  }

  // Terms & Conditions
  getTermsUrl(): UrlTree {
    return this.router.createUrlTree(['/terms']);
  }

  navigateToTerms(): Promise<boolean> {
    return this.router.navigateByUrl(this.getTermsUrl());
  }

  // Privacy Policy
  getPrivacyUrl(): UrlTree {
    return this.router.createUrlTree(['/privacy']);
  }

  navigateToPrivacy(): Promise<boolean> {
    return this.router.navigateByUrl(this.getPrivacyUrl());
  }

  // Home
  getHomeUrl(): UrlTree {
    return this.router.createUrlTree(['/']);
  }

  navigateToHome(): Promise<boolean> {
    return this.router.navigateByUrl(this.getHomeUrl());
  }

  // Login
  getLoginUrl(): UrlTree {
    return this.router.createUrlTree(['/login']);
  }

  navigateToLogin(): Promise<boolean> {
    return this.router.navigateByUrl(this.getLoginUrl());
  }

  // User Settings
  getUserSettingsUrl(): UrlTree {
    return this.router.createUrlTree(['/user-settings']);
  }

  navigateToUserSettings(): Promise<boolean> {
    return this.router.navigateByUrl(this.getUserSettingsUrl());
  }

  // Example routes
  getExampleFormUrl(): UrlTree {
    return this.router.createUrlTree(['/example-form']);
  }

  navigateToExampleForm(): Promise<boolean> {
    return this.router.navigateByUrl(this.getExampleFormUrl());
  }

  getExampleTableUrl(): UrlTree {
    return this.router.createUrlTree(['/example-table']);
  }

  navigateToExampleTable(): Promise<boolean> {
    return this.router.navigateByUrl(this.getExampleTableUrl());
  }

  getExampleDialogsUrl(): UrlTree {
    return this.router.createUrlTree(['/example-dialogs']);
  }

  navigateToExampleDialogs(): Promise<boolean> {
    return this.router.navigate(['/example-dialogs']);
  }

  getExampleWebsocketsUrl(): UrlTree {
    return this.router.createUrlTree(['/example-websockets']);
  }

  navigateToExampleWebsockets(): Promise<boolean> {
    return this.router.navigate(['/example-websockets']);
  }

  getExampleFilesUrl(): UrlTree {
    return this.router.createUrlTree(['/example-files']);
  }

  navigateToExampleFiles(): Promise<boolean> {
    return this.router.navigateByUrl(this.getExampleFilesUrl());
  }

  // Dream Diary
  getDreamDiaryUrl(): UrlTree {
    return this.router.createUrlTree(['/dream-diary']);
  }

  navigateToDreamDiary(): Promise<boolean> {
    return this.router.navigateByUrl(this.getDreamDiaryUrl());
  }

  getDreamDiaryNewEntryUrl(): UrlTree {
    return this.router.createUrlTree(['/dream-diary/new']);
  }

  navigateToDreamDiaryNewEntry(): Promise<boolean> {
    return this.router.navigateByUrl(this.getDreamDiaryNewEntryUrl());
  }

  getDreamDiaryEditEntryUrl(entryId: number): UrlTree {
    return this.router.createUrlTree(['/dream-diary/edit', entryId]);
  }

  navigateToDreamDiaryEditEntry(entryId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getDreamDiaryEditEntryUrl(entryId));
  }

  // Genre Trainer
  getGenreTrainerUrl(): UrlTree {
    return this.router.createUrlTree(['/genre-trainer']);
  }

  navigateToGenreTrainer(): Promise<boolean> {
    return this.router.navigateByUrl(this.getGenreTrainerUrl());
  }

  // PDF Editor
  getPdfEditorUrl(): UrlTree {
    return this.router.createUrlTree(['/pdf-editor']);
  }

  navigateToPdfEditor(): Promise<boolean> {
    return this.router.navigateByUrl(this.getPdfEditorUrl());
  }

  // My Dashboard
  getMyDashboardUrl(): UrlTree {
    return this.router.createUrlTree(['/my-dashboard']);
  }

  navigateToMyDashboard(): Promise<boolean> {
    return this.router.navigateByUrl(this.getMyDashboardUrl());
  }

  // User Management (admin)
  getAdminUsersUrl(): UrlTree {
    return this.router.createUrlTree(['/admin/users']);
  }

  navigateToAdminUsers(): Promise<boolean> {
    return this.router.navigateByUrl(this.getAdminUsersUrl());
  }

  // Home Sweet Home (umbrella)
  getHomeSweetHomeUrl(): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home']);
  }

  navigateToHomeSweetHome(): Promise<boolean> {
    return this.router.navigateByUrl(this.getHomeSweetHomeUrl());
  }

  getRentersCrmUrl(): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/renters-crm']);
  }

  navigateToRentersCrm(): Promise<boolean> {
    return this.router.navigateByUrl(this.getRentersCrmUrl());
  }

  getRentersCrmNewProjectUrl(): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/renters-crm/projects/new']);
  }

  navigateToRentersCrmNewProject(): Promise<boolean> {
    return this.router.navigateByUrl(this.getRentersCrmNewProjectUrl());
  }

  getRentersCrmProjectUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/renters-crm/projects', projectId]);
  }

  navigateToRentersCrmProject(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getRentersCrmProjectUrl(projectId));
  }

  getRentersCrmEditProjectUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/renters-crm/projects', projectId, 'edit']);
  }

  navigateToRentersCrmEditProject(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getRentersCrmEditProjectUrl(projectId));
  }

  getRentersCrmNewRenterUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/renters-crm/projects', projectId, 'renters', 'new']);
  }

  navigateToRentersCrmNewRenter(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getRentersCrmNewRenterUrl(projectId));
  }

  getRentersCrmEditRenterUrl(projectId: number, renterId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/renters-crm/projects', projectId, 'renters', renterId, 'edit']);
  }

  navigateToRentersCrmEditRenter(projectId: number, renterId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getRentersCrmEditRenterUrl(projectId, renterId));
  }

  // Apartment Hunt (sub-app of Home Sweet Home)
  getApartmentHuntUrl(): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/apartment-hunt']);
  }

  navigateToApartmentHunt(): Promise<boolean> {
    return this.router.navigateByUrl(this.getApartmentHuntUrl());
  }

  getApartmentHuntNewProjectUrl(): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/apartment-hunt/projects/new']);
  }

  navigateToApartmentHuntNewProject(): Promise<boolean> {
    return this.router.navigateByUrl(this.getApartmentHuntNewProjectUrl());
  }

  getApartmentHuntProjectUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/apartment-hunt/projects', projectId]);
  }

  navigateToApartmentHuntProject(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getApartmentHuntProjectUrl(projectId));
  }

  getApartmentHuntEditProjectUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/apartment-hunt/projects', projectId, 'edit']);
  }

  navigateToApartmentHuntEditProject(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getApartmentHuntEditProjectUrl(projectId));
  }

  getApartmentHuntNewProspectUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/apartment-hunt/projects', projectId, 'prospects', 'new']);
  }

  navigateToApartmentHuntNewProspect(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getApartmentHuntNewProspectUrl(projectId));
  }

  getApartmentHuntEditProspectUrl(projectId: number, prospectId: number): UrlTree {
    return this.router.createUrlTree(['/home-sweet-home/apartment-hunt/projects', projectId, 'prospects', prospectId, 'edit']);
  }

  navigateToApartmentHuntEditProspect(projectId: number, prospectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getApartmentHuntEditProspectUrl(projectId, prospectId));
  }

  // Special Dates
  getSpecialDatesUrl(joinedCalendarId?: number): UrlTree {
    const queryParams = joinedCalendarId === undefined ? {} : {joined: joinedCalendarId};
    return this.router.createUrlTree(['/special-dates'], {queryParams});
  }

  navigateToSpecialDates(joinedCalendarId?: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getSpecialDatesUrl(joinedCalendarId));
  }

  // Shopping Lists
  getShoppingListsUrl(): UrlTree {
    return this.router.createUrlTree(['/shopping-lists']);
  }

  navigateToShoppingLists(): Promise<boolean> {
    return this.router.navigateByUrl(this.getShoppingListsUrl());
  }

  getShoppingListUrl(listId: number): UrlTree {
    return this.router.createUrlTree(['/shopping-lists/lists', listId]);
  }

  navigateToShoppingList(listId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getShoppingListUrl(listId));
  }

  // Task Management
  getTaskManagementUrl(): UrlTree {
    return this.router.createUrlTree(['/task-management']);
  }

  navigateToTaskManagement(): Promise<boolean> {
    return this.router.navigateByUrl(this.getTaskManagementUrl());
  }

  getTaskManagementNewProjectUrl(): UrlTree {
    return this.router.createUrlTree(['/task-management/projects/new']);
  }

  navigateToTaskManagementNewProject(): Promise<boolean> {
    return this.router.navigateByUrl(this.getTaskManagementNewProjectUrl());
  }

  getTaskProjectUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/task-management/projects', projectId]);
  }

  navigateToTaskProject(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getTaskProjectUrl(projectId));
  }

  getTaskProjectEditUrl(projectId: number): UrlTree {
    return this.router.createUrlTree(['/task-management/projects', projectId, 'edit']);
  }

  navigateToTaskProjectEdit(projectId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getTaskProjectEditUrl(projectId));
  }

  // Workout Plan
  getWorkoutPlanUrl(): UrlTree {
    return this.router.createUrlTree(['/workout-plan']);
  }

  navigateToWorkoutPlan(): Promise<boolean> {
    return this.router.navigateByUrl(this.getWorkoutPlanUrl());
  }

  getWorkoutPlanDetailUrl(planId: number): UrlTree {
    return this.router.createUrlTree(['/workout-plan/plans', planId]);
  }

  navigateToWorkoutPlanDetail(planId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getWorkoutPlanDetailUrl(planId));
  }

  getWorkoutSessionUrl(sessionId: number): UrlTree {
    return this.router.createUrlTree(['/workout-plan/sessions', sessionId]);
  }

  navigateToWorkoutSession(sessionId: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getWorkoutSessionUrl(sessionId));
  }

  getWorkoutProgressUrl(exerciseId?: number): UrlTree {
    return this.router.createUrlTree(['/workout-plan/progress'], {
      queryParams: exerciseId !== undefined ? {exercise: exerciseId} : {},
    });
  }

  navigateToWorkoutProgress(exerciseId?: number): Promise<boolean> {
    return this.router.navigateByUrl(this.getWorkoutProgressUrl(exerciseId));
  }
}
