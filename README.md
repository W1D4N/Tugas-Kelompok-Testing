# AniList Software Testing – Test Scenarios

## Project Information

- **Website:** https://anilist.co/
- **API Documentation:** https://docs.anilist.co/
- **GraphQL Endpoint:** https://graphql.anilist.co
- **API Testing Tool:** Postman
- **Interface Testing Tool:** Selenium
- **Repository:** AniList Software Testing
- **Total Members:** 4
- **Total Test Scenarios:** 40

---

# Member 1 – Anime List Management

## 1. API Testing

### API-001 – Add Anime to List
- **Description:** Add an anime to the user's anime list using `SaveMediaListEntry`.
- **Expected Result:** Anime is successfully added to the user's list with the selected status.

### API-002 – Update Anime Status
- **Description:** Change the status of an anime in the user's list.
- **Expected Result:** Anime status is successfully updated.

### API-003 – Update Episode Progress
- **Description:** Update the watched episode progress of an anime.
- **Expected Result:** Episode progress is successfully saved.

### API-004 – Update Anime Score
- **Description:** Change the score of an anime in the user's list.
- **Expected Result:** Anime score is successfully updated.

### API-005 – Delete Anime from List
- **Description:** Delete an anime entry using `DeleteMediaListEntry`.
- **Expected Result:** Anime entry is successfully removed from the user's list.

## 2. Interface Testing

### UI-001 – Add Anime to List
- **Description:** Add an anime to the user's list through the AniList interface.
- **Expected Result:** Anime appears in the user's anime list.

### UI-002 – Update Anime Status
- **Description:** Change an anime's status, for example from Watching to Completed.
- **Expected Result:** New status is saved and displayed.

### UI-003 – Update Episode Progress
- **Description:** Update the watched episode progress through the anime list interface.
- **Expected Result:** Updated episode progress is displayed.

### UI-004 – Update Anime Score
- **Description:** Change an anime's score through the interface.
- **Expected Result:** Updated score is successfully saved.

### UI-005 – Delete Anime from List
- **Description:** Remove an anime from the user's list through the interface.
- **Expected Result:** Anime is no longer displayed in the user's list.

---

# Member 2 – Favorites Management

## 1. API Testing

### API-006 – Add Anime to Favorites
- **Description:** Add an anime to the user's favorites using `ToggleFavourite`.
- **Expected Result:** Anime is added to the user's favorites.

### API-007 – Remove Anime from Favorites
- **Description:** Remove an anime from the user's favorites.
- **Expected Result:** Anime is removed from the user's favorites.

### API-008 – Add Manga to Favorites
- **Description:** Add a manga to the user's favorites.
- **Expected Result:** Manga is added to the user's favorites.

### API-009 – Add Character to Favorites
- **Description:** Add a character to the user's favorites.
- **Expected Result:** Character is added to the user's favorites.

### API-010 – Update Favorites Order
- **Description:** Change the order of items in the user's favorites.
- **Expected Result:** Favorite item order is successfully updated.

## 2. Interface Testing

### UI-006 – Add Anime to Favorites
- **Description:** Add an anime to favorites through the interface.
- **Expected Result:** Anime appears in the user's favorites.

### UI-007 – Remove Anime from Favorites
- **Description:** Remove an anime from favorites through the interface.
- **Expected Result:** Anime disappears from the user's favorites.

### UI-008 – Add Manga to Favorites
- **Description:** Add a manga to favorites through the interface.
- **Expected Result:** Manga appears in the user's favorites.

### UI-009 – Add Character to Favorites
- **Description:** Add a character to favorites through the interface.
- **Expected Result:** Character appears in the user's favorites.

### UI-010 – Update Favorites Order
- **Description:** Change the order of favorite items through the interface.
- **Expected Result:** Favorite items appear in the updated order.

---

# Member 3 – Social Interaction

## 1. API Testing

### API-011 – Create Text Activity
- **Description:** Create a text activity using `SaveTextActivity`.
- **Expected Result:** New activity is successfully published.

### API-012 – Like Activity
- **Description:** Like another user's activity using `ToggleLike`.
- **Expected Result:** Activity receives the user's like.

### API-013 – Unlike Activity
- **Description:** Remove a previously given like from an activity.
- **Expected Result:** User's like is successfully removed.

### API-014 – Reply to Activity
- **Description:** Reply to an activity using `SaveActivityReply`.
- **Expected Result:** Reply is successfully posted.

### API-015 – Delete Activity
- **Description:** Delete an activity created by the user using `DeleteActivity`.
- **Expected Result:** Activity is successfully deleted.

## 2. Interface Testing

### UI-011 – Create Text Activity
- **Description:** Create and publish a text activity through the interface.
- **Expected Result:** New activity appears on the user's activity feed.

### UI-012 – Like Activity
- **Description:** Like another user's activity.
- **Expected Result:** Like is registered and the like count is updated.

### UI-013 – Unlike Activity
- **Description:** Unlike an activity that the user has previously liked.
- **Expected Result:** Like is removed and the like count is updated.

### UI-014 – Reply to Activity
- **Description:** Post a reply to an activity.
- **Expected Result:** Reply appears in the activity's reply section.

### UI-015 – Delete Activity
- **Description:** Delete an activity created by the user.
- **Expected Result:** Deleted activity no longer appears in the feed.

---

# Member 4 – Review & Community

## 1. API Testing

### API-016 – Create Review
- **Description:** Create a review using `SaveReview`.
- **Expected Result:** Review is successfully created and saved.

### API-017 – Update Review
- **Description:** Update an existing review.
- **Expected Result:** Review content is successfully updated.

### API-018 – Delete Review
- **Description:** Delete an existing review.
- **Expected Result:** Review is successfully removed.

### API-019 – Create Discussion Thread
- **Description:** Create a discussion thread using `SaveThread`.
- **Expected Result:** New discussion thread is successfully published.

### API-020 – Comment on Discussion Thread
- **Description:** Post a comment using `SaveThreadComment`.
- **Expected Result:** Comment is successfully posted.

## 2. Interface Testing

### UI-016 – Create Review
- **Description:** Create and publish a review for an anime through the interface.
- **Expected Result:** Review appears in the anime's review section.

### UI-017 – Update Review
- **Description:** Edit a review previously created by the user.
- **Expected Result:** Updated review content is displayed.

### UI-018 – Delete Review
- **Description:** Delete a review created by the user.
- **Expected Result:** Review is removed from the review section.

### UI-019 – Create Discussion Thread
- **Description:** Create and publish a discussion thread.
- **Expected Result:** New thread appears in the discussion section.

### UI-020 – Comment on Discussion Thread
- **Description:** Post a comment on an existing discussion thread.
- **Expected Result:** Comment appears in the thread's comment section.



