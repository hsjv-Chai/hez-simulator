import { integer, sqliteTable, text, index, uniqueIndex } from 'drizzle-orm/sqlite-core';

export const batches = sqliteTable('batches', {
  id: text('id').primaryKey(),
  receiptHash: text('receipt_hash').notNull(),
  created: integer('created').notNull(),
  updated: integer('updated').notNull(),
  stage: text('stage').notNull(),
  details: text('details').notNull(),
  manifest: text('manifest').notNull(),
  bytes: integer('bytes').notNull(),
  timeline: text('timeline').notNull()
}, t => [
  uniqueIndex('idx_receipt').on(t.receiptHash),
  index('idx_stage_changed').on(t.stage, t.updated),
  index('idx_time').on(t.created)
]);

// No visitor names, e-mail addresses, IPs or file names in the roster or quotas.
export const reviewers = sqliteTable('reviewers', {
  code: text('code').primaryKey(),
  identity: text('identity').notNull(),
  role: text('role').notNull(),
  created: integer('created').notNull(),
  label: text('label').notNull()
}, t => [uniqueIndex('idx_identity').on(t.identity)]);

export const budgets = sqliteTable('budgets', {
  scope: text('scope').primaryKey(),
  until: integer('until').notNull(),
  writes: integer('writes').notNull(),
  bytes: integer('bytes').notNull()
});
