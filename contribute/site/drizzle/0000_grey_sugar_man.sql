CREATE TABLE `batches` (
	`id` text PRIMARY KEY NOT NULL,
	`receipt_hash` text NOT NULL,
	`created` integer NOT NULL,
	`updated` integer NOT NULL,
	`stage` text NOT NULL,
	`details` text NOT NULL,
	`manifest` text NOT NULL,
	`bytes` integer NOT NULL,
	`timeline` text NOT NULL
);
--> statement-breakpoint
CREATE UNIQUE INDEX `idx_receipt` ON `batches` (`receipt_hash`);--> statement-breakpoint
CREATE INDEX `idx_stage_changed` ON `batches` (`stage`,`updated`);--> statement-breakpoint
CREATE INDEX `idx_time` ON `batches` (`created`);--> statement-breakpoint
CREATE TABLE `budgets` (
	`scope` text PRIMARY KEY NOT NULL,
	`until` integer NOT NULL,
	`writes` integer NOT NULL,
	`bytes` integer NOT NULL
);
--> statement-breakpoint
CREATE TABLE `reviewers` (
	`code` text PRIMARY KEY NOT NULL,
	`identity` text NOT NULL,
	`role` text NOT NULL,
	`created` integer NOT NULL,
	`label` text NOT NULL
);
--> statement-breakpoint
CREATE UNIQUE INDEX `idx_identity` ON `reviewers` (`identity`);