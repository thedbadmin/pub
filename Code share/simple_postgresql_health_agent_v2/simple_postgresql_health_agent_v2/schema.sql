CREATE TABLE IF NOT EXISTS conversations (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 title text NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS messages (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 conversation_id bigint NOT NULL REFERENCES conversations(id),
 role text NOT NULL CHECK(role IN ('user','assistant','tool')),
 content text NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS messages_conversation_idx ON messages(conversation_id,id);
CREATE INDEX IF NOT EXISTS messages_search_idx ON messages USING gin(to_tsvector('simple',content));
