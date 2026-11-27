<template>
  <div class="simulation-panel">
    <!-- Top Control Bar -->
    <div class="control-bar">
      <div class="status-group">
        <!-- Twitter Platform progress -->
        <div
          class="platform-status twitter"
          :class="{
            active: runStatus.twitter_running,
            completed: runStatus.twitter_completed,
          }"
        >
          <div class="platform-header">
            <svg
              class="platform-icon"
              viewBox="0 0 24 24"
              width="14"
              height="14"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="2" y1="12" x2="22" y2="12"></line>
              <path
                d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"
              ></path>
            </svg>
            <span class="platform-name">Info Plaza</span>
            <span v-if="runStatus.twitter_completed" class="status-badge">
              <svg
                viewBox="0 0 24 24"
                width="12"
                height="12"
                fill="none"
                stroke="currentColor"
                stroke-width="3"
              >
                <polyline points="20 6 9 17 4 12"></polyline>
              </svg>
            </span>
          </div>
          <div class="platform-stats">
            <span class="stat">
              <span class="stat-label">ROUND</span>
              <span class="stat-value mono"
                >{{ runStatus.twitter_current_round || 0
                }}<span class="stat-total"
                  >/{{ runStatus.total_rounds || maxRounds || '-' }}</span
                ></span
              >
            </span>
            <span class="stat">
              <span class="stat-label">Elapsed Time</span>
              <span class="stat-value mono">{{ twitterElapsedTime }}</span>
            </span>
            <span class="stat">
              <span class="stat-label">ACTS</span>
              <span class="stat-value mono">{{
                runStatus.twitter_actions_count || 0
              }}</span>
            </span>
          </div>

          <!-- New Feature: Global Event Broadcast -->
          <div class="global-broadcast" v-if="isRunning">
            <div class="broadcast-header">GLOBAL EVENT BROADCAST</div>
            <div class="broadcast-input-group">
              <input
                type="text"
                v-model="broadcastMessage"
                placeholder="Inject global event (e.g. Market Crash)..."
                aria-label="Inject global event (e.g. Market Crash)..."
                @keyup.enter="sendBroadcast"
              />
              <button @click="sendBroadcast" :disabled="!broadcastMessage">
                INJECT
              </button>
            </div>
          </div>

          <!-- New Feature: News Digest -->
          <div class="news-digest" v-if="newsDigest.length > 0">
            <div class="digest-header">LATEST TRENDING NEWS</div>
            <div class="digest-items">
              <div
                class="digest-item"
                v-for="(news, index) in newsDigest"
                :key="index"
              >
                <span class="digest-agent">@{{ news.author }}</span
                >: {{ news.content }}
                <span class="digest-engagement"
                  >(Engagement: {{ news.engagement }})</span
                >
              </div>
            </div>
          </div>

          <!-- Available action prompts -->
          <div class="actions-tooltip">
            <div class="tooltip-title">Available Actions</div>
            <div class="tooltip-actions">
              <span class="tooltip-action">POST</span>
              <span class="tooltip-action">LIKE</span>
              <span class="tooltip-action">REPOST</span>
              <span class="tooltip-action">QUOTE</span>
              <span class="tooltip-action">FOLLOW</span>
              <span class="tooltip-action">IDLE</span>
            </div>
          </div>
        </div>
        <!-- Reddit Platform progress -->
        <div
          class="platform-status reddit"
          :class="{
            active: runStatus.reddit_running,
            completed: runStatus.reddit_completed,
          }"
        >
          <div class="platform-header">
            <svg
              class="platform-icon"
              viewBox="0 0 24 24"
              width="14"
              height="14"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <path
                d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"
              ></path>
            </svg>
            <span class="platform-name">Topic Community</span>
            <span v-if="runStatus.reddit_completed" class="status-badge">
              <svg
                viewBox="0 0 24 24"
                width="12"
                height="12"
                fill="none"
                stroke="currentColor"
                stroke-width="3"
              >
                <polyline points="20 6 9 17 4 12"></polyline>
              </svg>
            </span>
          </div>
          <div class="platform-stats">
            <span class="stat">
              <span class="stat-label">ROUND</span>
              <span class="stat-value mono"
                >{{ runStatus.reddit_current_round || 0
                }}<span class="stat-total"
                  >/{{ runStatus.total_rounds || maxRounds || '-' }}</span
                ></span
              >
            </span>
            <span class="stat">
              <span class="stat-label">Elapsed Time</span>
              <span class="stat-value mono">{{ redditElapsedTime }}</span>
            </span>
            <span class="stat">
              <span class="stat-label">ACTS</span>
              <span class="stat-value mono">{{
                runStatus.reddit_actions_count || 0
              }}</span>
            </span>
          </div>
          <!-- Available action prompts -->
          <div class="actions-tooltip">
            <div class="tooltip-title">Available Actions</div>
            <div class="tooltip-actions">
              <span class="tooltip-action">POST</span>
              <span class="tooltip-action">COMMENT</span>
              <span class="tooltip-action">LIKE</span>
              <span class="tooltip-action">DISLIKE</span>
              <span class="tooltip-action">SEARCH</span>
              <span class="tooltip-action">TREND</span>
              <span class="tooltip-action">FOLLOW</span>
              <span class="tooltip-action">MUTE</span>
              <span class="tooltip-action">REFRESH</span>
              <span class="tooltip-action">IDLE</span>
            </div>
          </div>
        </div>
      </div>
      <div class="action-controls">
        <button
          class="action-btn secondary"
          style="
            margin-right: 10px;
            border: 1px solid #ccc;
            background: white;
            color: black;
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 12px;
            cursor: pointer;
          "
          v-if="phase === 1 || phase === 2"
          @click="createCheckpoint"
          :disabled="isCreatingCheckpoint"
        >
          {{ isCreatingCheckpoint ? 'Saving...' : 'Save Checkpoint' }}
        </button>
        <button
          class="action-btn secondary"
          style="
            margin-right: 10px;
            border: 1px solid #ccc;
            background: white;
            color: black;
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 12px;
            cursor: pointer;
          "
          v-if="phase === 1"
          @click="showEventModal = true"
        >
          Inject Global Event
        </button>
        <button
          class="action-btn primary"
          :disabled="phase !== 2 || isGeneratingReport"
          @click="handleNextStep"
        >
          <span v-if="isGeneratingReport" class="loading-spinner-small"></span>
          {{
            isGeneratingReport
              ? 'Starting...'
              : 'Start generating results report'
          }}
          <span v-if="!isGeneratingReport" class="arrow-icon">→</span>
        </button>
      </div>
    </div>
    <!-- Temporal Timeline Scrubber -->
    <TemporalTimeline
      :current-round="currentRound"
      :max-rounds="maxRounds"
      :event-density="simulationMetrics.eventDensity"
      @scrub="handleTimelineScrub"
      @seek="handleTimelineSeek"
    />
    <!-- Agent Profile Drawer -->
    <AgentProfileDrawer
      :is-open="isAgentProfileOpen"
      :agent="selectedAgentProfile"
      @close="isAgentProfileOpen = false"
    />
    <!-- Main Content: Dual Timeline -->
    <div class="main-content-area" ref="scrollContainer">
      <!-- Timeline Header -->
      <div class="timeline-header" v-if="allActions.length > 0">
        <div class="timeline-stats">
          <span class="total-count"
            >TOTAL EVENTS:
            <span class="mono">{{ allActions.length }}</span></span
          >
          <span class="platform-breakdown">
            <span class="breakdown-item twitter">
              <svg
                class="mini-icon"
                viewBox="0 0 24 24"
                width="12"
                height="12"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="2" y1="12" x2="22" y2="12"></line>
                <path
                  d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"
                ></path>
              </svg>
              <span class="mono">{{
                simulationMetrics.twitterActionsCount
              }}</span>
            </span>
            <span class="breakdown-divider">/</span>
            <span class="breakdown-item reddit">
              <svg
                class="mini-icon"
                viewBox="0 0 24 24"
                width="12"
                height="12"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path
                  d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"
                ></path>
              </svg>
              <span class="mono">{{
                simulationMetrics.redditActionsCount
              }}</span>
            </span>
          </span>
        </div>
      </div>
      <!-- 5 World Class Features Panel -->
      <div class="features-panel">
        <h3 class="panel-title">Corax CoLAB World Class Features</h3>
        <div class="features-grid">
          <div class="feature-card">
            <h4>Topic Trend Analyzer</h4>
            <div class="trend-list" v-if="topicTrends.length">
              <span
                v-for="trend in topicTrends"
                :key="trend.topic"
                class="trend-tag"
              >
                #{{ trend.topic }} ({{ trend.count }})
              </span>
            </div>
            <div v-else class="empty-state">No trends found</div>
          </div>
          <div class="feature-card">
            <h4>Influence Leaderboard</h4>
            <ol class="leaderboard-list" v-if="influenceLeaderboard.length">
              <li v-for="lb in influenceLeaderboard" :key="lb.agent">
                <span class="agent-name">{{ lb.agent }}</span>
                <span class="agent-score">{{ lb.score }} pts</span>
              </li>
            </ol>
            <div v-else class="empty-state">No influence data</div>
          </div>
          <div class="feature-card">
            <h4>Anomaly Alerts</h4>
            <ul class="anomaly-list" v-if="worldClassAnomalies.length">
              <li
                v-for="(anomaly, idx) in worldClassAnomalies"
                :key="idx"
                class="anomaly-item"
              >
                <span class="severity" :class="anomaly.severity.toLowerCase()"
                  >[{{ anomaly.severity }}]</span
                >
                {{ anomaly.description }}
              </li>
            </ul>
            <div v-else class="empty-state">No anomalies detected</div>
          </div>
          <div class="feature-card">
            <h4>Simulation Replay Engine</h4>
            <div v-if="replayEvents.length">
              <p>{{ replayEvents.length }} total events recorded.</p>
              <button
                class="corax-btn replay-btn"
                @click="playReplay"
                :disabled="isPlaying"
              >
                {{ isPlaying ? 'Playing...' : 'Play Simulation' }}
              </button>
              <div class="replay-viewport" v-if="currentReplayEvent">
                <span class="replay-platform"
                  >[{{ currentReplayEvent.platform }}]</span
                >
                <strong>{{ currentReplayEvent.agent }}</strong
                >:
                <p>{{ currentReplayEvent.content }}</p>
                <small>{{
                  new Date(currentReplayEvent.timestamp).toLocaleString()
                }}</small>
              </div>
            </div>
            <div v-else class="empty-state">No replay data</div>
          </div>
          <div class="feature-card">
            <h4>Relationship Network</h4>
            <div class="network-stats" v-if="relationshipNetwork">
              <p>Nodes: {{ relationshipNetwork.nodes.length }}</p>
              <p>Links: {{ relationshipNetwork.links.length }}</p>
              <div class="network-viz">
                <svg viewBox="0 0 400 150" width="100%" height="150">
                  <g>
                    <line
                      v-for="(link, i) in processedNetwork.links"
                      :key="'link-' + i"
                      :x1="link.x1"
                      :y1="link.y1"
                      :x2="link.x2"
                      :y2="link.y2"
                      stroke="#555"
                      :stroke-width="link.weight"
                      opacity="0.5"
                    />
                    <circle
                      v-for="(node, i) in processedNetwork.nodes"
                      :key="'node-' + i"
                      :cx="node.cx"
                      :cy="node.cy"
                      r="4"
                      fill="#888"
                    />
                  </g>
                </svg>
              </div>
            </div>
            <div v-else class="empty-state">No network data</div>
          </div>
        </div>
        <div class="actions-row">
          <button class="corax-btn" @click="fetchNewFeaturesData">
            Refresh World Class Features
          </button>
        </div>
      </div>
      <!-- Timeline Feed -->
      <div class="timeline-feed">
        <div class="timeline-axis"></div>
        <TransitionGroup name="timeline-item">
          <div
            v-for="action in chronologicalActions"
            :key="
              action._uniqueId ||
              action.id ||
              `${action.timestamp}-${action.agent_id}`
            "
            class="timeline-item"
            :class="action.platform"
          >
            <div class="timeline-marker">
              <div class="marker-dot"></div>
            </div>
            <div class="timeline-card">
              <div class="card-header">
                <div class="agent-info">
                  <div class="avatar-initials">
                    {{ (action.agent_name || 'A')[0] }}
                  </div>
                  <span
                    class="agent-name"
                    @click.stop="openAgentProfile(action.agent_name)"
                    style="cursor: pointer; text-decoration: underline"
                    role="button"
                    tabindex="0"
                    @keydown.enter.prevent.stop="
                      openAgentProfile(action.agent_name)
                    "
                    @keydown.space.prevent.stop="
                      openAgentProfile(action.agent_name)
                    "
                    aria-label="Interactive Element"
                    >{{ action.agent_name }}</span
                  >
                </div>
                <div class="header-meta">
                  <div class="platform-indicator">
                    <svg
                      v-if="action.platform === 'twitter'"
                      viewBox="0 0 24 24"
                      width="12"
                      height="12"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <circle cx="12" cy="12" r="10"></circle>
                      <line x1="2" y1="12" x2="22" y2="12"></line>
                      <path
                        d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"
                      ></path>
                    </svg>
                    <svg
                      v-else
                      viewBox="0 0 24 24"
                      width="12"
                      height="12"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path
                        d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"
                      ></path>
                    </svg>
                  </div>
                  <div
                    class="action-badge"
                    :class="getActionTypeClass(action.action_type)"
                  >
                    {{ getActionTypeLabel(action.action_type) }}
                  </div>
                </div>
              </div>
              <div class="card-body">
                <!-- CREATE_POST: post -->
                <div
                  v-if="
                    action.action_type === 'CREATE_POST' &&
                    action.action_args?.content
                  "
                  class="content-text main-text"
                >
                  {{ action.action_args.content }}
                </div>
                <!-- QUOTE_POST: quote post -->
                <template v-if="action.action_type === 'QUOTE_POST'">
                  <div
                    v-if="action.action_args?.quote_content"
                    class="content-text"
                  >
                    {{ action.action_args.quote_content }}
                  </div>
                  <div
                    v-if="action.action_args?.original_content"
                    class="quoted-block"
                  >
                    <div class="quote-header">
                      <svg
                        class="icon-small"
                        viewBox="0 0 24 24"
                        width="12"
                        height="12"
                        fill="none"
                        stroke="currentColor"
                        stroke-width="2"
                      >
                        <path
                          d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"
                        ></path>
                        <path
                          d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"
                        ></path>
                      </svg>
                      <span class="quote-label"
                        >@{{
                          action.action_args.original_author_name || 'User'
                        }}</span
                      >
                    </div>
                    <div class="quote-text">
                      {{
                        truncateContent(
                          action.action_args.original_content,
                          150
                        )
                      }}
                    </div>
                  </div>
                </template>
                <!-- REPOST: Retweet post -->
                <template v-if="action.action_type === 'REPOST'">
                  <div class="repost-info">
                    <svg
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <polyline points="17 1 21 5 17 9"></polyline>
                      <path d="M3 11V9a4 4 0 0 1 4-4h14"></path>
                      <polyline points="7 23 3 19 7 15"></polyline>
                      <path d="M21 13v2a4 4 0 0 1-4 4H3"></path>
                    </svg>
                    <span class="repost-label"
                      >Reposted from @{{
                        action.action_args?.original_author_name || 'User'
                      }}</span
                    >
                  </div>
                  <div
                    v-if="action.action_args?.original_content"
                    class="repost-content"
                  >
                    {{
                      truncateContent(action.action_args.original_content, 200)
                    }}
                  </div>
                </template>
                <!-- LIKE_POST: Like the post -->
                <template v-if="action.action_type === 'LIKE_POST'">
                  <div class="like-info">
                    <svg
                      class="icon-small filled"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="currentColor"
                    >
                      <path
                        d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"
                      ></path>
                    </svg>
                    <span class="like-label"
                      >Liked @{{
                        action.action_args?.post_author_name || 'User'
                      }}'s post</span
                    >
                  </div>
                  <div
                    v-if="action.action_args?.post_content"
                    class="liked-content"
                  >
                    "{{
                      truncateContent(action.action_args.post_content, 120)
                    }}"
                  </div>
                </template>
                <!-- CREATE_COMMENT: Leave a comment -->
                <template v-if="action.action_type === 'CREATE_COMMENT'">
                  <div v-if="action.action_args?.content" class="content-text">
                    {{ action.action_args.content }}
                  </div>
                  <div
                    v-if="action.action_args?.post_id"
                    class="comment-context"
                  >
                    <svg
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="12"
                      height="12"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path
                        d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"
                      ></path>
                    </svg>
                    <span>Reply to post #{{ action.action_args.post_id }}</span>
                  </div>
                </template>
                <!-- SEARCH_POSTS: Search posts -->
                <template v-if="action.action_type === 'SEARCH_POSTS'">
                  <div class="search-info">
                    <svg
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <circle cx="11" cy="11" r="8"></circle>
                      <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                    </svg>
                    <span class="search-label">Search Query:</span>
                    <span class="search-query"
                      >"{{ action.action_args?.query || '' }}"</span
                    >
                  </div>
                </template>
                <!-- FOLLOW: Follow users -->
                <template v-if="action.action_type === 'FOLLOW'">
                  <div class="follow-info">
                    <svg
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path
                        d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"
                      ></path>
                      <circle cx="8.5" cy="7" r="4"></circle>
                      <line x1="20" y1="8" x2="20" y2="14"></line>
                      <line x1="23" y1="11" x2="17" y2="11"></line>
                    </svg>
                    <span class="follow-label"
                      >Followed @{{
                        action.action_args?.target_user ||
                        action.action_args?.user_id ||
                        'User'
                      }}</span
                    >
                  </div>
                </template>
                <!-- UPVOTE / DOWNVOTE -->
                <template
                  v-if="
                    action.action_type === 'UPVOTE_POST' ||
                    action.action_type === 'DOWNVOTE_POST'
                  "
                >
                  <div class="vote-info">
                    <svg
                      v-if="action.action_type === 'UPVOTE_POST'"
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <polyline points="18 15 12 9 6 15"></polyline>
                    </svg>
                    <svg
                      v-else
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <polyline points="6 9 12 15 18 9"></polyline>
                    </svg>
                    <span class="vote-label"
                      >{{
                        action.action_type === 'UPVOTE_POST'
                          ? 'Upvoted'
                          : 'Downvoted'
                      }}
                      Post</span
                    >
                  </div>
                  <div
                    v-if="action.action_args?.post_content"
                    class="voted-content"
                  >
                    "{{
                      truncateContent(action.action_args.post_content, 120)
                    }}"
                  </div>
                </template>
                <!-- DO_NOTHING: No action (silent) -->
                <template v-if="action.action_type === 'DO_NOTHING'">
                  <div class="idle-info">
                    <svg
                      class="icon-small"
                      viewBox="0 0 24 24"
                      width="14"
                      height="14"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <circle cx="12" cy="12" r="10"></circle>
                      <line x1="12" y1="8" x2="12" y2="12"></line>
                      <line x1="12" y1="16" x2="12.01" y2="16"></line>
                    </svg>
                    <span class="idle-label">Action Skipped</span>
                  </div>
                </template>
                <!-- Generic fallback: unknown type or has content but not processed as above -->
                <div
                  v-if="
                    ![
                      'CREATE_POST',
                      'QUOTE_POST',
                      'REPOST',
                      'LIKE_POST',
                      'CREATE_COMMENT',
                      'SEARCH_POSTS',
                      'FOLLOW',
                      'UPVOTE_POST',
                      'DOWNVOTE_POST',
                      'DO_NOTHING',
                    ].includes(action.action_type) &&
                    action.action_args?.content
                  "
                  class="content-text"
                >
                  {{ action.action_args.content }}
                </div>
              </div>
              <div class="card-footer">
                <span class="time-tag"
                  >R{{ action.round_num }} •
                  {{ formatActionTime(action.timestamp) }}</span
                >
                <!-- Platform tag removed as it is in header now -->
              </div>
            </div>
          </div>
        </TransitionGroup>
        <div v-if="allActions.length === 0" class="waiting-state">
          <div class="pulse-ring"></div>
          <span>Waiting for agent actions...</span>
        </div>
      </div>
    </div>
    <!-- Bottom Info / Logs -->
    <div class="system-logs">
      <div class="log-header">
        <span class="log-title">SIMULATION MONITOR</span>
        <span class="log-id">{{ simulationId || 'NO_SIMULATION' }}</span>
      </div>
      <div class="log-content" ref="logContent">
        <div class="log-line" v-for="(log, idx) in systemLogs" :key="idx">
          <span class="log-time">{{ log.time }}</span>
          <span class="log-msg">{{ log.msg }}</span>
        </div>
      </div>
    </div>
  </div>
  <!-- Global Event Modal -->
  <div v-if="showEventModal" class="event-modal-overlay">
    <div class="event-modal">
      <div class="modal-header">
        <h3>Inject Global Event</h3>
        <button
          class="close-btn"
          aria-label="Close modal"
          @click="showEventModal = false"
        >
          ×
        </button>
      </div>
      <div class="modal-body">
        <p>
          This will inject a sudden event/news into the simulation memory space.
        </p>
        <textarea
          aria-label="Inject Event Content"
          v-model="newEventText"
          placeholder="Inject Breaking News..."
          rows="4"
          style="
            width: 100%;
            margin-top: 10px;
            padding: 8px;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-family: inherit;
            resize: vertical;
          "
        ></textarea>
      </div>
      <div
        class="modal-footer"
        style="
          margin-top: 15px;
          display: flex;
          justify-content: flex-end;
          gap: 10px;
        "
      >
        <button
          style="
            padding: 6px 12px;
            border-radius: 4px;
            border: 1px solid #ccc;
            background: white;
            cursor: pointer;
          "
          @click="showEventModal = false"
        >
          Cancel
        </button>
        <button
          style="
            padding: 6px 12px;
            border-radius: 4px;
            border: none;
            background: #e74c3c;
            color: white;
            cursor: pointer;
          "
          @click="triggerGlobalEvent"
        >
          Inject
        </button>
      </div>
    </div>
    <!-- Global Event Injection Modal -->
    <div
      v-if="showEventModal"
      class="modal-overlay"
      @click="showEventModal = false"
      role="button"
      tabindex="0"
      @keydown.enter.prevent="showEventModal = false"
      @keydown.space.prevent="showEventModal = false"
      aria-label="Interactive Element"
    >
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Inject Global Event (Chaos Engine)</h3>
          <button
            class="close-btn"
            aria-label="Close modal"
            @click="showEventModal = false"
          >
            ×
          </button>
        </div>
        <div class="modal-body">
          <p class="modal-desc">
            Inject a breaking news or global event to observe how the agent
            swarm reacts.
          </p>
          <div class="form-group">
            <label>Event Content:</label>
            <textarea
              aria-label="Modify Goal Content"
              v-model="eventContent"
              placeholder="Inject Event..."
            ></textarea>
          </div>
          <div class="form-group">
            <label>Platform Target:</label>
            <select v-model="eventPlatform">
              <option value="">Both Platforms</option>
              <option value="twitter">Info Plaza Only</option>
              <option value="reddit">Topic Community Only</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showEventModal = false">
            Cancel
          </button>
          <button
            class="submit-btn"
            :disabled="isInjecting || !eventContent"
            @click="injectEvent"
          >
            <span v-if="isInjecting" class="spinner"></span>
            {{ isInjecting ? 'Injecting...' : 'Deploy Event' }}
          </button>
        </div>
      </div>
    </div>
    <!-- Hive-Mind Consensus Poll Modal -->
    <div
      v-if="showPollModal"
      class="modal-overlay"
      @click="showPollModal = false"
      role="button"
      tabindex="0"
      @keydown.enter.prevent="showPollModal = false"
      @keydown.space.prevent="showPollModal = false"
      aria-label="Interactive Element"
    >
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Hive-Mind Consensus Poll</h3>
          <button
            class="close-btn"
            aria-label="Close modal"
            @click="showPollModal = false"
          >
            ×
          </button>
        </div>
        <div class="modal-body">
          <p class="modal-desc">
            Force all agents to pause and vote on a specific query based on
            their current persona and memories.
          </p>
          <div class="form-group">
            <label>Question (Yes/No/Abstain):</label>
            <input
              aria-label="Keyword Filter"
              type="text"
              v-model="pollQuestion"
              placeholder="Poll Swarm..."
              style="
                width: 100%;
                background: #000;
                border: 1px solid #444;
                color: #fff;
                padding: 10px;
                border-radius: 4px;
                font-family: inherit;
              "
            />
          </div>
          <div class="form-group">
            <label>Platform Target:</label>
            <select v-model="pollPlatform">
              <option value="">Both Platforms</option>
              <option value="twitter">Info Plaza Only</option>
              <option value="reddit">Topic Community Only</option>
            </select>
          </div>
          <div v-if="pollResults" class="poll-results">
            <h4>Results ({{ pollResults.total_agents }} agents voted)</h4>
            <div class="poll-bar">
              <div
                class="yes-bar"
                :style="{
                  width:
                    (pollResults.votes.yes / pollResults.total_agents) * 100 +
                    '%',
                }"
              >
                Yes ({{ pollResults.votes.yes }})
              </div>
              <div
                class="no-bar"
                :style="{
                  width:
                    (pollResults.votes.no / pollResults.total_agents) * 100 +
                    '%',
                }"
              >
                No ({{ pollResults.votes.no }})
              </div>
              <div
                class="abstain-bar"
                :style="{
                  width:
                    (pollResults.votes.abstain / pollResults.total_agents) *
                      100 +
                    '%',
                }"
              >
                Abstain ({{ pollResults.votes.abstain }})
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showPollModal = false">
            Close
          </button>
          <button
            class="submit-btn"
            :disabled="isPolling || !pollQuestion"
            @click="triggerPoll"
          >
            <span v-if="isPolling" class="spinner"></span>
            {{ isPolling ? 'Asking Swarm...' : 'Trigger Poll' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
<script setup>
import {
  getSimulationReplay,
  getRelationshipNetwork,
  getTopicTrends,
  getInfluenceLeaderboard,
  getAnomalies,
} from '../api/new_features';
/* eslint-disable no-unused-vars */
import {
  ref,
  shallowRef,
  triggerRef,
  computed,
  watch,
  onMounted,
  onUnmounted,
  nextTick,
} from 'vue';
import { useRouter } from 'vue-router';
import {
  startSimulation,
  stopSimulation,
  getRunStatus,
  getRunStatusDetail,
} from '../api/simulation';
import { generateReport } from '../api/report';
import socket, { onDebouncedSimulationUpdate } from '../api/socket.js';
const props = defineProps({
  simulationId: String,
  maxRounds: Number, // fromStep2The maximum number of rounds passed in
  minutesPerRound: {
    type: Number,
    default: 30, // Default every round30minute
  },
  projectData: Object,
  graphData: Object,
  systemLogs: Array,
});
const emit = defineEmits(['go-back', 'next-step', 'add-log', 'update-status']);
const router = useRouter();
// State
const isGeneratingReport = ref(false);
const showPollModal = ref(false);
const memeticKeyword = ref('');
const memeticResult = ref(null);
const volatilityScore = ref(0);
const volatilityStatus = ref('Calm');
const vixStatusStyle = computed(() => {
  if (volatilityScore.value > 80)
    return {
      background: '#fef2f2',
      color: '#ef4444',
      border: '1px solid #fecaca',
    };
  if (volatilityScore.value > 50)
    return {
      background: '#fefce8',
      color: '#eab308',
      border: '1px solid #fef08a',
    };
  if (volatilityScore.value > 25)
    return {
      background: '#eff6ff',
      color: '#3b82f6',
      border: '1px solid #bfdbfe',
    };
  return {
    background: '#f0fdf4',
    color: '#10b981',
    border: '1px solid #bbf7d0',
  };
});
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5001';
const getApiUrl = () => {
  return typeof API_URL !== 'undefined' ? API_URL : '';
};
const createSnapshot = async () => {
  try {
    const response = await fetch(
      `${getApiUrl()}/api/simulation/${props.simulationId}/snapshot`,
      { method: 'POST' }
    );
    const data = await response.json();
    if (data.success) {
      alert('Chronos Snapshot Created Successfully!');
    } else {
      alert('Failed to create snapshot: ' + data.error);
    }
  } catch (err) {
    console.error('Snapshot err', err);
  }
};
const topicTrends = ref([]);
const influenceLeaderboard = ref([]);
const worldClassAnomalies = ref([]);
const relationshipNetwork = ref(null);
const replayEvents = ref([]);
const currentReplayEvent = ref(null);
const isPlaying = ref(false);
const processedNetwork = computed(() => {
  if (!relationshipNetwork.value || !relationshipNetwork.value.nodes)
    return null;
  const nodes = [];
  const rawNodes = relationshipNetwork.value.nodes;
  for (let i = 0, len = rawNodes.length; i < len; i++) {
    const n = rawNodes[i];
    const angle = (i / len) * Math.PI * 2;
    const cx = 200 + 150 * Math.cos(angle);
    const cy = 75 + 50 * Math.sin(angle);
    nodes.push({ ...n, cx, cy, index: i });
  }
  const nodeMap = {};
  nodes.forEach((n) => {
    nodeMap[n.id] = n;
  });
  const links = [];
  const rawLinks = relationshipNetwork.value.links;
  for (let i = 0, len = rawLinks.length; i < len; i++) {
    const l = rawLinks[i];
    const sourceNode = nodeMap[l.source];
    const targetNode = nodeMap[l.target];
    links.push({
      ...l,
      x1: sourceNode ? sourceNode.cx : 200,
      y1: sourceNode ? sourceNode.cy : 75,
      x2: targetNode ? targetNode.cx : 200,
      y2: targetNode ? targetNode.cy : 75,
    });
  }
  return { nodes, links };
});
const playReplay = async () => {
  if (isPlaying.value || !replayEvents.value.length) return;
  isPlaying.value = true;
  for (const event of replayEvents.value) {
    currentReplayEvent.value = event;
    await new Promise((r) => setTimeout(r, 500));
  }
  isPlaying.value = false;
};
async function fetchNewFeaturesData() {
  if (!props.simulationId) return;
  try {
    const [trendsRes, lbRes, anomaliesRes, networkRes, replayRes] =
      await Promise.all([
        getTopicTrends(props.simulationId),
        getInfluenceLeaderboard(props.simulationId),
        getAnomalies(props.simulationId),
        getRelationshipNetwork(props.simulationId),
        getSimulationReplay(props.simulationId),
      ]);
    if (trendsRes.success) topicTrends.value = trendsRes.trends;
    if (lbRes.success) influenceLeaderboard.value = lbRes.leaderboard;
    if (anomaliesRes.success)
      worldClassAnomalies.value = anomaliesRes.anomalies;
    if (networkRes.success) relationshipNetwork.value = networkRes.network;
    if (replayRes.success) replayEvents.value = replayRes.events;
  } catch (err) {
    console.error('Error fetching new features', err);
  }
}
const restoreSnapshot = async () => {
  try {
    const response = await fetch(
      `${getApiUrl()}/api/simulation/${props.simulationId}/snapshot/restore`,
      { method: 'POST' }
    );
    const data = await response.json();
    if (data.success) {
      alert('Timeline Restored Successfully! Refreshing state...');
      // checkStatus();
      updateVolatility();
      fetchNewFeaturesData();
    } else {
      alert('Failed to restore snapshot: ' + data.error);
    }
  } catch (err) {
    console.error('Restore err', err);
  }
};
const trackMeme = async () => {
  if (!memeticKeyword.value) return;
  try {
    const response = await fetch(
      `${getApiUrl()}/api/simulation/${props.simulationId}/memetic_tracker?keyword=${encodeURIComponent(memeticKeyword.value)}`
    );
    const data = await response.json();
    if (data.success) {
      memeticResult.value = data;
    }
  } catch (err) {
    console.error('Memetic tracker err', err);
  }
};
const updateVolatility = async () => {
  try {
    const response = await fetch(
      `${getApiUrl()}/api/simulation/${props.simulationId}/volatility`
    );
    const data = await response.json();
    if (data.success) {
      volatilityScore.value = data.volatility;
      volatilityStatus.value = data.status;
    }
  } catch (err) {
    // Ignore silently
  }
};
const pollQuestion = ref('');
const pollPlatform = ref('');
const isPolling = ref(false);
const pollResults = ref(null);
const triggerPoll = async () => {
  if (!pollQuestion.value) return;
  isPolling.value = true;
  pollResults.value = null;
  try {
    const response = await fetch(
      `${import.meta.env.VITE_BACKEND_URL || 'http://localhost:5001'}/api/simulation/${props.simulationId}/poll`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: pollQuestion.value,
          platform: pollPlatform.value || null,
        }),
      }
    );
    const data = await response.json();
    if (data.success) {
      pollResults.value = data.data;
    } else {
      alert(`Poll failed: ${data.error}`);
    }
  } catch (error) {
    console.error('Failed to trigger poll:', error);
    alert('Network error while polling');
  } finally {
    isPolling.value = false;
  }
};
const showEventModal = ref(false);
const eventContent = ref('');
const eventPlatform = ref('');
const isInjecting = ref(false);
const injectEvent = async () => {
  if (!eventContent.value) return;
  isInjecting.value = true;
  try {
    const response = await fetch(
      `${import.meta.env.VITE_BACKEND_URL || 'http://localhost:5001'}/api/simulation/${props.simulationId}/inject`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: eventContent.value,
          platform: eventPlatform.value || null,
        }),
      }
    );
    const data = await response.json();
    if (data.success) {
      showEventModal.value = false;
      eventContent.value = '';
      // Show success toast
      alert('Event injected successfully!');
    } else {
      alert(`Injection failed: ${data.error}`);
    }
  } catch (error) {
    console.error('Failed to inject event:', error);
    alert('Network error while injecting event');
  } finally {
    isInjecting.value = false;
  }
};
const phase = ref(0); // 0: Not started, 1: Running, 2: Completed
const isStarting = ref(false);
const isStopping = ref(false);
const startError = ref(null);
const runStatus = ref({});
const allActions = shallowRef([]);
const lastAction = computed(() => {
  if (allActions.value.length === 0) return null;
  return allActions.value[allActions.value.length - 1];
});
// Single pass over allActions to compute metrics
const simulationMetrics = computed(() => {
  const metrics = {
    twitterActionsCount: 0,
    redditActionsCount: 0,
    anomalies: [],
    eventDensity: [],
  };
  const density = new Array(props.maxRounds > 0 ? props.maxRounds : 0).fill(0);
  for (const action of allActions.value) {
    // Count platforms
    if (action.platform === 'twitter') metrics.twitterActionsCount++;
    else if (action.platform === 'reddit') metrics.redditActionsCount++;
    // Collect anomalies
    if (action.action_type === 'anomaly_detected') {
      metrics.anomalies.push(action);
    }
    // Calculate density
    if (action.round > 0 && action.round <= props.maxRounds) {
      density[action.round - 1]++;
    }
  }
  // Format anomalies
  // Format anomalies without using slice to avoid proxy overhead
  if (metrics.anomalies.length > 5) {
    const startIdx = metrics.anomalies.length - 5;
    const temp = [];
    for (let i = startIdx; i < metrics.anomalies.length; i++) {
      temp.push(metrics.anomalies[i]);
    }
    metrics.anomalies = temp.reverse();
  } else {
    metrics.anomalies.reverse();
  }
  // Format density
  if (props.maxRounds > 0) {
    const maxDensity = Math.max(...density, 1);
    metrics.eventDensity = density.map((count) => (count / maxDensity) * 100);
  }
  return metrics;
});
// All actions (incremental accumulation)
const actionIds = ref(new Set()); // Action for deduplicationIDgather
const scrollContainer = ref(null);
// Display actions in chronological order (newest at the end, i.e. at the bottom)
const chronologicalActions = computed(() => {
  // ⚡ Optimization: Removed  on allActions.value to prevent O(N) array allocation overhead
  // Since allActions can have up to 5,000 items and is updated frequently, cloning the array
  // repeatedly causes massive memory allocation and GC pressure. When scrubRound is null,
  // we can safely return the shallowRef directly. When filtering, .filter() creates a new array anyway.
  if (scrubRound.value !== null) {
    const filtered = [];
    for (let i = 0; i < allActions.value.length; i++) {
      if (allActions.value[i].round <= scrubRound.value) {
        filtered.push(allActions.value[i]);
      }
    }
    return filtered;
  }
  return allActions.value;
});
const anomalies = computed(() => simulationMetrics.value.anomalies);
const eventDensity = computed(() => simulationMetrics.value.eventDensity);
// Action count for each platform
const twitterActionsCount = computed(
  () => simulationMetrics.value.twitterActionsCount
);
const redditActionsCount = computed(
  () => simulationMetrics.value.redditActionsCount
);
// Format simulation elapsed time (calculated in terms of rounds and minutes per round)
const formatElapsedTime = (currentRound) => {
  if (!currentRound || currentRound <= 0) return '0h 0m';
  const totalMinutes = currentRound * props.minutesPerRound;
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  return `${hours}h ${minutes}m`;
};
// TwitterSimulated elapsed time for the platform
const twitterElapsedTime = computed(() => {
  return formatElapsedTime(runStatus.value.twitter_current_round || 0);
});
// RedditSimulated elapsed time for the platform
const redditElapsedTime = computed(() => {
  return formatElapsedTime(runStatus.value.reddit_current_round || 0);
});
// Methods
const addLog = (msg) => {
  emit('add-log', msg);
};
// Reset all state (for restarting simulation)
const resetAllState = () => {
  phase.value = 0;
  runStatus.value = {};
  allActions.value = [];
  actionIds.value = new Set();
  prevTwitterRound.value = 0;
  prevRedditRound.value = 0;
  startError.value = null;
  isStarting.value = false;
  isStopping.value = false;
  stopPolling(); // Stop polling that may have existed before
};
// Live Multi-Agent Simulation
const doStartSimulation = async () => {
  if (!props.simulationId) {
    addLog('Error: missing simulationId');
    return;
  }
  // Reset all states first to ensure they are not affected by the last simulation
  resetAllState();
  isStarting.value = true;
  startError.value = null;
  addLog('Starting dual platform parallel simulation...');
  emit('update-status', 'processing');
  try {
    const params = {
      simulation_id: props.simulationId,
      platform: 'parallel',
      force: true, // force restart
      enable_graph_memory_update: true, // Enable dynamic map updates
    };
    if (props.maxRounds) {
      params.max_rounds = props.maxRounds;
      addLog(`Set the maximum number of simulation rounds: ${props.maxRounds}`);
    }
    addLog('Dynamic map update mode has been turned on');
    const res = await startSimulation(params);
    if (res.success && res.data) {
      if (res.data.force_restarted) {
        addLog('✓ Cleaned old simulation logs, restarted simulation');
      }
      addLog('✓ Simulation engine started successfully');
      addLog(`  ├─ PID: ${res.data.process_pid || '-'}`);
      phase.value = 1;
      runStatus.value = res.data;
      startStatusPolling();
      startDetailPolling();
    } else {
      startError.value = res.error || 'Startup failed';
      addLog(`✗ Startup failed: ${res.error || 'unknown error'}`);
      emit('update-status', 'error');
    }
  } catch (err) {
    startError.value = err.message;
    addLog(`✗ Startup exception: ${err.message}`);
    emit('update-status', 'error');
  } finally {
    isStarting.value = false;
  }
};
// Stop simulation
const handleStopSimulation = async () => {
  if (!props.simulationId) return;
  isStopping.value = true;
  addLog('Stopping simulation...');
  try {
    const res = await stopSimulation({ simulation_id: props.simulationId });
    if (res.success) {
      addLog('✓ Simulation has stopped');
      phase.value = 2;
      stopPolling();
      emit('update-status', 'completed');
    } else {
      addLog(`Stop failed: ${res.error || 'unknown error'}`);
    }
  } catch (err) {
    addLog(`stop exception: ${err.message}`);
  } finally {
    isStopping.value = false;
  }
};
// Polling status
let statusTimer = null;
let detailTimer = null;
const startStatusPolling = () => {
  statusTimer = setInterval(fetchRunStatus, 2000);
};
const startDetailPolling = () => {
  detailTimer = setInterval(fetchRunStatusDetail, 3000);
};
const stopPolling = () => {
  if (statusTimer) {
    clearInterval(statusTimer);
    statusTimer = null;
  }
  if (detailTimer) {
    clearInterval(detailTimer);
    detailTimer = null;
  }
};
// Track the last round of each platform to detect changes and output logs
const prevTwitterRound = ref(0);
const prevRedditRound = ref(0);
const fetchRunStatus = async () => {
  if (!props.simulationId) return;
  try {
    const res = await getRunStatus(props.simulationId);
    fetchNewFeaturesData();
    if (res.success && res.data) {
      const data = res.data;
      runStatus.value = data;
      // Detect round changes on each platform separately and output logs
      if (data.twitter_current_round > prevTwitterRound.value) {
        addLog(
          `[Plaza] R${data.twitter_current_round}/${data.total_rounds} | T:${data.twitter_simulated_hours || 0}h | A:${data.twitter_actions_count}`
        );
        prevTwitterRound.value = data.twitter_current_round;
      }
      if (data.reddit_current_round > prevRedditRound.value) {
        addLog(
          `[Community] R${data.reddit_current_round}/${data.total_rounds} | T:${data.reddit_simulated_hours || 0}h | A:${data.reddit_actions_count}`
        );
        prevRedditRound.value = data.reddit_current_round;
      }
      // Detects whether the simulation has completed (via runner_status Or the platform completes the status judgment)
      const isCompleted =
        data.runner_status === 'completed' || data.runner_status === 'stopped';
      // Extra check: If the backend hasn’t been updated yet runner_status, but the platform has reported completion
      // Pass detection twitter_completed and reddit_completed Status judgment
      const platformsCompleted = checkPlatformsCompleted(data);
      if (isCompleted || platformsCompleted) {
        if (platformsCompleted && !isCompleted) {
          addLog('✓ Detected that all platform simulations have ended');
        }
        addLog('✓ Simulation completed');
        phase.value = 2;
        stopPolling();
        emit('update-status', 'completed');
      }
    }
  } catch (err) {
    console.warn('Failed to obtain running status:', err);
  }
};
// Check if all enabled platforms have been completed
const checkPlatformsCompleted = (data) => {
  // If there is no platform data, return false
  if (!data) return false;
  // Check the completion status of each platform
  const twitterCompleted = data.twitter_completed === true;
  const redditCompleted = data.reddit_completed === true;
  // If at least one platform has completed, check if all enabled platforms have completed
  // pass actions_count Determine whether the platform is enabled (if count > 0 or running once for true
  const twitterEnabled =
    data.twitter_actions_count > 0 || data.twitter_running || twitterCompleted;
  const redditEnabled =
    data.reddit_actions_count > 0 || data.reddit_running || redditCompleted;
  // If no platform is enabled, return false
  if (!twitterEnabled && !redditEnabled) return false;
  // Check that all enabled platforms have been completed
  if (twitterEnabled && !twitterCompleted) return false;
  if (redditEnabled && !redditCompleted) return false;
  return true;
};
const fetchRunStatusDetail = async () => {
  if (!props.simulationId) return;
  try {
    const res = await getRunStatusDetail(props.simulationId);
    if (res.success && res.data) {
      // use all_actions Get the full list of actions
      const serverActions = res.data.all_actions || [];
      // Incrementally add new actions (remove duplication)
      let newActionsAdded = 0;
      const newActions = [];
      serverActions.forEach((action) => {
        // generate uniqueID
        const actionId =
          action.id ||
          `${action.timestamp}-${action.platform}-${action.agent_id}-${action.action_type}`;
        if (!actionIds.value.has(actionId)) {
          actionIds.value.add(actionId);
          newActions.push({
            ...action,
            _uniqueId: actionId,
          });
          newActionsAdded++;
        }
      });
      if (newActionsAdded > 0) {
        allActions.value.push(...newActions);
        if (allActions.value.length > 5000) {
          allActions.value.splice(0, allActions.value.length - 5000);
        }
        triggerRef(allActions); // Trigger reactivity for shallowRef
      }
      // No automatic scrolling, allowing users to view the timeline freely
      // New actions will be added at the bottom
    }
  } catch (err) {
    console.warn('Failed to get detailed status:', err);
  }
};
// Helpers
const getActionTypeLabel = (type) => {
  const labels = {
    CREATE_POST: 'POST',
    REPOST: 'REPOST',
    LIKE_POST: 'LIKE',
    CREATE_COMMENT: 'COMMENT',
    LIKE_COMMENT: 'LIKE',
    DO_NOTHING: 'IDLE',
    FOLLOW: 'FOLLOW',
    SEARCH_POSTS: 'SEARCH',
    QUOTE_POST: 'QUOTE',
    UPVOTE_POST: 'UPVOTE',
    DOWNVOTE_POST: 'DOWNVOTE',
  };
  return labels[type] || type || 'UNKNOWN';
};
const getActionTypeClass = (type) => {
  const classes = {
    CREATE_POST: 'badge-post',
    REPOST: 'badge-action',
    LIKE_POST: 'badge-action',
    CREATE_COMMENT: 'badge-comment',
    LIKE_COMMENT: 'badge-action',
    QUOTE_POST: 'badge-post',
    FOLLOW: 'badge-meta',
    SEARCH_POSTS: 'badge-meta',
    UPVOTE_POST: 'badge-action',
    DOWNVOTE_POST: 'badge-action',
    DO_NOTHING: 'badge-idle',
  };
  return classes[type] || 'badge-default';
};
const truncateContent = (content, maxLength = 100) => {
  if (!content) return '';
  if (content.length > maxLength)
    return content.substring(0, maxLength) + '...';
  return content;
};
const formatActionTime = (timestamp) => {
  if (!timestamp) return '';
  try {
    return new Date(timestamp).toLocaleTimeString('en-US', {
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  } catch {
    return '';
  }
};
const handleNextStep = async () => {
  if (!props.simulationId) {
    addLog('Error: missing simulationId');
    return;
  }
  if (isGeneratingReport.value) {
    addLog('Analytics & Reporting request has been sent, please wait....');
    return;
  }
  isGeneratingReport.value = true;
  addLog('Starting report generation...');
  try {
    const res = await generateReport({
      simulation_id: props.simulationId,
      force_regenerate: true,
    });
    if (res.success && res.data) {
      const reportId = res.data.report_id;
      addLog(`✓ Analytics & Reporting task started: ${reportId}`);
      // Jump to report page
      router.push({ name: 'Report', params: { reportId } });
    } else {
      addLog(
        `✗ Failed to start report generation: ${res.error || 'unknown error'}`
      );
      isGeneratingReport.value = false;
    }
  } catch (err) {
    addLog(`✗ Start report generation exception: ${err.message}`);
    isGeneratingReport.value = false;
  }
};
// Scroll log to bottom
const logContent = ref(null);
watch(
  () => props.systemLogs?.length,
  () => {
    nextTick(() => {
      if (logContent.value) {
        logContent.value.scrollTop = logContent.value.scrollHeight;
      }
    });
  }
);
onMounted(() => {
  addLog('Step3 Simulation run initialization');
  fetchNewFeaturesData();
  if (props.simulationId) {
    doStartSimulation();
  }
  socket.connect();
  onDebouncedSimulationUpdate((data) => {
    if (data && data.simulation_id === props.simulationId) {
      addLog(
        `[WebSocket Update] Status: ${data.status}, Round: ${data.current_round}/${data.total_rounds}`
      );
      // Update basic metrics dynamically
      // statusInfo.value.status = data.status;
      // statusInfo.value.current_round = data.current_round;
      // statusInfo.value.total_rounds = data.total_rounds;
      if (data.status === 'completed' && phase.value !== 2) {
        phase.value = 2;
        addLog('Simulation finished via real-time WebSocket payload.');
      }
    }
  }, 500);
});
onUnmounted(() => {
  stopPolling();
  socket.disconnect();
});
import TemporalTimeline from './TemporalTimeline.vue';
import SentimentDashboard from './SentimentDashboard.vue';
import AgentProfileDrawer from './AgentProfileDrawer.vue';
// Feature 4 methods (Stubs for demonstration)
const isAgentProfileOpen = ref(false);
const selectedAgentProfile = ref({});
const openAgentProfile = (agentName) => {
  selectedAgentProfile.value = {
    name: agentName,
    persona: 'Simulated Entity',
    description:
      'A digital representation operating within the simulation constraints. Memory and personality vectors are procedurally generated.',
  };
  isAgentProfileOpen.value = true;
};
const scrubRound = ref(null);
const handleTimelineScrub = (round) => {
  scrubRound.value = round;
};
const handleTimelineSeek = (round) => {
  scrubRound.value = null;
  // If we had a mechanism to actually rewind simulation state, it would go here.
  // For now, we just reset the visual scrub.
};
</script>
<style scoped>
.event-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}
.event-modal {
  background: white;
  border-radius: 8px;
  padding: 20px;
  width: 400px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  font-family: 'JetBrains Mono', monospace;
}
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border-color);
  padding-bottom: 10px;
}
.close-btn {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
}
.modal-body p {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 10px;
}
.anomaly-radar {
  margin-top: 15px;
  background: rgba(255, 68, 68, 0.05);
  border: 1px solid rgba(255, 68, 68, 0.2);
  border-radius: 6px;
  padding: 12px;
}
.radar-header {
  font-family: var(--font-mono);
  font-size: 11px;
  color: #ff4444;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
}
.radar-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 150px;
  overflow-y: auto;
}
.anomaly-item {
  font-size: 12px;
  padding: 8px;
  border-left: 2px solid;
  background: rgba(0, 0, 0, 0.2);
  display: flex;
  gap: 8px;
}
.anomaly-item.high {
  border-color: #ff4444;
  color: #ff8888;
}
.anomaly-item.medium {
  border-color: #ffaa00;
  color: #ffcc66;
}
.anomaly-item.low {
  border-color: #44ccff;
  color: #88ddff;
}
.anomaly-time {
  font-family: var(--font-mono);
  opacity: 0.6;
}
.anomaly-platform {
  font-family: var(--font-mono);
  font-weight: bold;
}
.poll-results {
  margin-top: 20px;
  background: rgba(255, 255, 255, 0.05);
  padding: 16px;
  border-radius: 6px;
}
.poll-results h4 {
  margin-top: 0;
  margin-bottom: 12px;
  font-family: var(--font-mono);
}
.poll-bar {
  display: flex;
  height: 24px;
  border-radius: 4px;
  overflow: hidden;
  font-size: 11px;
  font-family: var(--font-mono);
  text-align: center;
  line-height: 24px;
  color: var(--text-primary);
  font-weight: bold;
}
.yes-bar {
  background: #4caf50;
  transition: width 0.5s;
}
.no-bar {
  background: #f44336;
  transition: width 0.5s;
}
.abstain-bar {
  background: #9e9e9e;
  transition: width 0.5s;
}
</style>
<style scoped>
.simulation-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-primary);
  font-family: 'Space Grotesk', system-ui, sans-serif;
  overflow: hidden;
}
/* --- Control Bar --- */
.control-bar {
  background-color: var(--bg-primary);
  padding: 12px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border-color);
  z-index: 10;
  height: 64px;
}
.status-group {
  display: flex;
  gap: 12px;
}
/* Platform Status Cards */
.platform-status {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 6px 12px;
  border-radius: 4px;
  background-color: var(--bg-secondary);
  border: 1px solid var(--border-color);
  opacity: 0.7;
  transition: all 0.3s;
  min-width: 140px;
  position: relative;
  cursor: pointer;
}
.platform-status.active {
  opacity: 1;
  border-color: var(--text-primary);
  background-color: var(--bg-primary);
}
.platform-status.completed {
  opacity: 1;
  border-color: var(--text-primary);
  background-color: var(--bg-tertiary);
}
/* Actions Tooltip */
.actions-tooltip {
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  margin-top: 8px;
  padding: 10px 14px;
  background-color: var(--bg-secondary);
  color: var(--text-primary);
  border-radius: 4px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  opacity: 0;
  visibility: hidden;
  transition: all 0.2s ease;
  z-index: 100;
  min-width: 180px;
  pointer-events: none;
}
.actions-tooltip::before {
  content: '';
  position: absolute;
  top: -6px;
  left: 50%;
  transform: translateX(-50%);
  border-left: 6px solid transparent;
  border-right: 6px solid transparent;
  border-bottom: 6px solid #000;
}
.platform-status:hover .actions-tooltip {
  opacity: 1;
  visibility: visible;
}
.tooltip-title {
  font-size: 10px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 8px;
}
.tooltip-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.tooltip-action {
  font-size: 10px;
  font-weight: 600;
  padding: 3px 8px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 2px;
  color: var(--text-primary);
  letter-spacing: 0.03em;
}
.platform-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 2px;
}
.platform-name {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-primary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.platform-status.twitter .platform-icon {
  color: var(--text-primary);
}
.platform-status.reddit .platform-icon {
  color: var(--text-primary);
}
.platform-stats {
  display: flex;
  gap: 10px;
}
.stat {
  display: flex;
  align-items: baseline;
  gap: 3px;
}
.stat-label {
  font-size: 8px;
  color: var(--text-muted);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.stat-value {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-primary);
}
/* Feature 2: Kinetic Typography Terminal Styles */
.terminal-feed {
  position: relative;
  background-color: var(--bg-secondary);
  color: var(--text-primary);
  padding: 20px;
  overflow-y: auto;
  overflow-x: hidden;
  height: calc(100vh - 200px); /* Fill space safely */
  font-family: 'JetBrains Mono', monospace;
  border-radius: 8px;
  border: 1px solid var(--border-highlight);
  box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.8);
  flex: 1;
}
.terminal-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 10;
}
.terminal-overlay.scanlines {
  background: linear-gradient(
    to bottom,
    rgba(255, 255, 255, 0),
    rgba(255, 255, 255, 0) 50%,
    rgba(0, 0, 0, 0.2) 50%,
    rgba(0, 0, 0, 0.2)
  );
  background-size: 100% 4px;
  opacity: 0.15;
}
.terminal-overlay.vignette {
  background: radial-gradient(
    circle,
    rgba(0, 0, 0, 0) 60%,
    rgba(0, 0, 0, 0.8) 100%
  );
}
.terminal-log-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.terminal-item {
  display: flex;
  flex-direction: column;
  border-left: 2px solid #333;
  padding-left: 12px;
  opacity: 0.9;
  transition: all 0.3s ease;
}
.terminal-item:hover {
  opacity: 1;
  border-left-color: var(--text-primary);
  background-color: rgba(255, 255, 255, 0.05);
}
.terminal-meta {
  font-size: 10px;
  display: flex;
  gap: 8px;
  margin-bottom: 4px;
  color: var(--text-muted);
  text-transform: uppercase;
}
.term-time {
  color: var(--text-secondary);
}
.term-platform {
  font-weight: bold;
}
.term-agent {
  color: var(--text-muted);
}
.term-action {
  color: var(--text-primary);
  background-color: var(--bg-tertiary);
  padding: 0 4px;
  border-radius: 2px;
}
.terminal-body {
  font-size: 13px;
  line-height: 1.5;
  word-break: break-word;
  color: #eaeaea;
}
.prompt-char {
  color: var(--text-secondary);
  margin-right: 8px;
  user-select: none;
}
.quote-text {
  color: var(--text-muted);
  font-style: italic;
  display: block;
  margin-top: 4px;
  border-left: 1px solid #444;
  padding-left: 8px;
}
/* Kinetic Typing Animation */
@keyframes typingEffect {
  from {
    width: 0;
    opacity: 0;
  }
  to {
    width: 100%;
    opacity: 1;
  }
}
@keyframes glitchLine {
  0% {
    transform: translateX(0);
    opacity: 1;
  }
  2% {
    transform: translateX(-2px);
    opacity: 0.8;
  }
  4% {
    transform: translateX(2px);
    opacity: 0.9;
  }
  6% {
    transform: translateX(0);
    opacity: 1;
  }
  100% {
    transform: translateX(0);
    opacity: 1;
  }
}
.terminal-item.new-entry .kinetic-type .term-content {
  display: inline-block;
  overflow: hidden;
  white-space: nowrap;
  animation: typingEffect 1s cubic-bezier(0.1, 0.8, 0.1, 1);
  border-right: 2px solid #fff;
}
/* For multi-line text that can't use white-space nowrap smoothly */
.terminal-item.new-entry {
  animation: glitchLine 4s infinite;
}
.terminal-item-enter-active,
.terminal-item-leave-active {
  transition: all 0.5s cubic-bezier(0.1, 0.8, 0.1, 1);
}
.terminal-item-enter-from {
  opacity: 0;
  transform: translateY(-20px);
}
.terminal-item-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
.stat-total,
.stat-unit {
  font-size: 9px;
  color: var(--text-muted);
  font-weight: 400;
}
.status-badge {
  margin-left: auto;
  color: var(--text-primary);
  display: flex;
  align-items: center;
}
/* Action Button */
.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  font-size: 13px;
  font-weight: 600;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.action-btn.primary {
  background-color: var(--bg-secondary);
  color: var(--text-primary);
}
.action-btn.primary:hover:not(:disabled) {
  background-color: var(--bg-tertiary);
}
.action-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}
/* --- Main Content Area --- */
.main-content-area {
  flex: 1;
  overflow-y: auto;
  position: relative;
  background-color: var(--bg-primary);
}
/* Timeline Header */
.timeline-header {
  position: sticky;
  top: 0;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(8px);
  padding: 12px 24px;
  border-bottom: 1px solid var(--border-color);
  z-index: 5;
  display: flex;
  justify-content: center;
}
.timeline-stats {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 11px;
  color: var(--text-secondary);
  background-color: var(--bg-tertiary);
  padding: 4px 12px;
  border-radius: 20px;
}
.total-count {
  font-weight: 600;
  color: var(--text-primary);
}
.platform-breakdown {
  display: flex;
  align-items: center;
  gap: 8px;
}
.breakdown-item {
  display: flex;
  align-items: center;
  gap: 4px;
}
.breakdown-divider {
  color: var(--text-secondary);
}
.breakdown-item.twitter {
  color: var(--text-primary);
}
.breakdown-item.reddit {
  color: var(--text-primary);
}
/* --- Timeline Feed --- */
.timeline-feed {
  padding: 24px 0;
  position: relative;
  min-height: 100%;
  max-width: 900px;
  margin: 0 auto;
}
.timeline-axis {
  position: absolute;
  left: 50%;
  top: 0;
  bottom: 0;
  width: 1px;
  background: #eaeaea; /* Cleaner line */
  transform: translateX(-50%);
}
.timeline-item {
  display: flex;
  justify-content: center;
  margin-bottom: 32px;
  position: relative;
  width: 100%;
}
.timeline-marker {
  position: absolute;
  left: 50%;
  top: 24px;
  width: 10px;
  height: 10px;
  background-color: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 50%;
  transform: translateX(-50%);
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
}
.marker-dot {
  width: 4px;
  height: 4px;
  background: #ccc;
  border-radius: 50%;
}
.timeline-item.twitter .marker-dot {
  background-color: var(--bg-secondary);
}
.timeline-item.reddit .marker-dot {
  background-color: var(--bg-secondary);
}
.timeline-item.twitter .timeline-marker {
  border-color: var(--text-primary);
}
.timeline-item.reddit .timeline-marker {
  border-color: var(--text-primary);
}
/* Card Layout */
.timeline-card {
  width: calc(100% - 48px);
  background-color: var(--bg-primary);
  border-radius: 2px;
  padding: 16px 20px;
  border: 1px solid var(--border-color);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.02);
  position: relative;
  transition: all 0.2s;
}
.timeline-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-color: var(--text-secondary);
}
/* Left side (Twitter) */
.timeline-item.twitter {
  justify-content: flex-start;
  padding-right: 50%;
}
.timeline-item.twitter .timeline-card {
  margin-left: auto;
  margin-right: 32px; /* Gap from axis */
}
/* Right side (Reddit) */
.timeline-item.reddit {
  justify-content: flex-end;
  padding-left: 50%;
}
.timeline-item.reddit .timeline-card {
  margin-right: auto;
  margin-left: 32px; /* Gap from axis */
}
/* Card Content Styles */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f5f5f5;
}
.agent-info {
  display: flex;
  align-items: center;
  gap: 10px;
}
.avatar-initials {
  width: 24px;
  height: 24px;
  background-color: var(--bg-secondary);
  color: var(--text-primary);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}
.agent-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}
.header-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}
.platform-indicator {
  color: var(--text-muted);
  display: flex;
  align-items: center;
}
.action-badge {
  font-size: 9px;
  padding: 2px 6px;
  border-radius: 2px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border: 1px solid transparent;
}
/* Monochromatic Badges */
.badge-post {
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
  border-color: var(--border-color);
}
.badge-comment {
  background-color: var(--bg-tertiary);
  color: var(--text-secondary);
  border-color: var(--border-color);
}
.badge-action {
  background-color: var(--bg-primary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}
.badge-meta {
  background-color: var(--bg-secondary);
  color: var(--text-muted);
  border: 1px dashed var(--border-color);
}
.badge-idle {
  opacity: 0.5;
}
.content-text {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-primary);
  margin-bottom: 10px;
}
.content-text.main-text {
  font-size: 14px;
  color: var(--text-primary);
}
/* Info Blocks (Quote, Repost, etc) */
.quoted-block,
.repost-content {
  background-color: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  padding: 10px 12px;
  border-radius: 2px;
  margin-top: 8px;
  font-size: 12px;
  color: var(--text-secondary);
}
.quote-header,
.repost-info,
.like-info,
.search-info,
.follow-info,
.vote-info,
.idle-info,
.comment-context {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
  font-size: 11px;
  color: var(--text-secondary);
}
.icon-small {
  color: var(--text-muted);
}
.icon-small.filled {
  color: var(--text-muted); /* Keep icons neutral unless highlighted */
}
.search-query {
  font-family: 'JetBrains Mono', monospace;
  background-color: var(--bg-tertiary);
  padding: 0 4px;
  border-radius: 2px;
}
.card-footer {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
  font-size: 10px;
  color: var(--text-muted);
  font-family: 'JetBrains Mono', monospace;
}
/* Waiting State */
.waiting-state {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  color: var(--text-muted);
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}
.pulse-ring {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid var(--border-color);
  animation: ripple 2s infinite;
}
@keyframes ripple {
  0% {
    transform: scale(0.8);
    opacity: 1;
    border-color: var(--text-muted);
  }
  100% {
    transform: scale(2.5);
    opacity: 0;
    border-color: var(--border-color);
  }
}
/* Animation */
.timeline-item-enter-active,
.timeline-item-leave-active {
  transition: all 0.4s cubic-bezier(0.165, 0.84, 0.44, 1);
}
.timeline-item-enter-from {
  opacity: 0;
  transform: translateY(20px);
}
.timeline-item-leave-to {
  opacity: 0;
}
/* Logs */
.system-logs {
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
  padding: 16px;
  font-family: 'JetBrains Mono', monospace;
  border-top: 1px solid var(--border-highlight);
  flex-shrink: 0;
}
.log-header {
  display: flex;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-highlight);
  padding-bottom: 8px;
  margin-bottom: 8px;
  font-size: 10px;
  color: var(--text-secondary);
}
.log-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
  height: 100px;
  overflow-y: auto;
  padding-right: 4px;
}
.log-content::-webkit-scrollbar {
  width: 4px;
}
.log-content::-webkit-scrollbar-thumb {
  background-color: var(--bg-tertiary);
  border-radius: 2px;
}
.log-line {
  font-size: 11px;
  display: flex;
  gap: 12px;
  line-height: 1.5;
}
.log-time {
  color: var(--text-secondary);
  min-width: 75px;
}
.log-msg {
  color: var(--text-secondary);
  word-break: break-all;
}
.mono {
  font-family: 'JetBrains Mono', monospace;
}
/* Loading spinner for button */
.loading-spinner-small {
  display: inline-block;
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: var(--text-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-right: 6px;
}
.anomaly-radar {
  margin-top: 15px;
  background: rgba(255, 68, 68, 0.05);
  border: 1px solid rgba(255, 68, 68, 0.2);
  border-radius: 6px;
  padding: 12px;
}
.radar-header {
  font-family: var(--font-mono);
  font-size: 11px;
  color: #ff4444;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
}
.radar-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 150px;
  overflow-y: auto;
}
.anomaly-item {
  font-size: 12px;
  padding: 8px;
  border-left: 2px solid;
  background: rgba(0, 0, 0, 0.2);
  display: flex;
  gap: 8px;
}
.anomaly-item.high {
  border-color: #ff4444;
  color: #ff8888;
}
.anomaly-item.medium {
  border-color: #ffaa00;
  color: #ffcc66;
}
.anomaly-item.low {
  border-color: #44ccff;
  color: #88ddff;
}
.anomaly-time {
  font-family: var(--font-mono);
  opacity: 0.6;
}
.anomaly-platform {
  font-family: var(--font-mono);
  font-weight: bold;
}
.poll-results {
  margin-top: 20px;
  background: rgba(255, 255, 255, 0.05);
  padding: 16px;
  border-radius: 6px;
}
.poll-results h4 {
  margin-top: 0;
  margin-bottom: 12px;
  font-family: var(--font-mono);
}
.poll-bar {
  display: flex;
  height: 24px;
  border-radius: 4px;
  overflow: hidden;
  font-size: 11px;
  font-family: var(--font-mono);
  text-align: center;
  line-height: 24px;
  color: var(--text-primary);
  font-weight: bold;
}
.yes-bar {
  background: #4caf50;
  transition: width 0.5s;
}
.no-bar {
  background: #f44336;
  transition: width 0.5s;
}
.abstain-bar {
  background: #9e9e9e;
  transition: width 0.5s;
}
</style>
<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}
.modal-content {
  background: var(--bg-color, #111);
  color: var(--text-color, #fff);
  width: 500px;
  border: 1px solid var(--border-color, #333);
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.8);
}
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  border-bottom: 1px solid var(--border-highlight);
  padding-bottom: 12px;
}
.modal-desc {
  font-size: 14px;
  color: var(--text-muted);
  margin-bottom: 20px;
}
.form-group {
  margin-bottom: 20px;
}
.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: var(--text-muted);
}
.form-group textarea,
.form-group select {
  width: 100%;
  background-color: var(--bg-secondary);
  border: 1px solid #444;
  color: var(--text-primary);
  padding: 10px;
  border-radius: 4px;
  font-family: inherit;
}
.form-group textarea {
  height: 100px;
  resize: vertical;
}
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}
.cancel-btn,
.submit-btn {
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-family: inherit;
}
.cancel-btn {
  background: transparent;
  border: 1px solid #555;
  color: var(--text-muted);
}
.submit-btn {
  background-color: var(--bg-primary);
  color: var(--text-primary);
  border: none;
  font-weight: bold;
}
.submit-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.anomaly-radar {
  margin-top: 15px;
  background: rgba(255, 68, 68, 0.05);
  border: 1px solid rgba(255, 68, 68, 0.2);
  border-radius: 6px;
  padding: 12px;
}
.radar-header {
  font-family: var(--font-mono);
  font-size: 11px;
  color: #ff4444;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
}
.radar-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 150px;
  overflow-y: auto;
}
.anomaly-item {
  font-size: 12px;
  padding: 8px;
  border-left: 2px solid;
  background: rgba(0, 0, 0, 0.2);
  display: flex;
  gap: 8px;
}
.anomaly-item.high {
  border-color: #ff4444;
  color: #ff8888;
}
.anomaly-item.medium {
  border-color: #ffaa00;
  color: #ffcc66;
}
.anomaly-item.low {
  border-color: #44ccff;
  color: #88ddff;
}
.anomaly-time {
  font-family: var(--font-mono);
  opacity: 0.6;
}
.anomaly-platform {
  font-family: var(--font-mono);
  font-weight: bold;
}
.poll-results {
  margin-top: 20px;
  background: rgba(255, 255, 255, 0.05);
  padding: 16px;
  border-radius: 6px;
}
.poll-results h4 {
  margin-top: 0;
  margin-bottom: 12px;
  font-family: var(--font-mono);
}
.poll-bar {
  display: flex;
  height: 24px;
  border-radius: 4px;
  overflow: hidden;
  font-size: 11px;
  font-family: var(--font-mono);
  text-align: center;
  line-height: 24px;
  color: var(--text-primary);
  font-weight: bold;
}
.yes-bar {
  background: #4caf50;
  transition: width 0.5s;
}
.no-bar {
  background: #f44336;
  transition: width 0.5s;
}
.abstain-bar {
  background: #9e9e9e;
  transition: width 0.5s;
}
.features-panel {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 16px;
  margin-top: 16px;
}
.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}
.feature-card {
  background: var(--bg-tertiary, #111);
  padding: 12px;
  border-radius: 6px;
  border: 1px solid var(--border-highlight);
}
.feature-card h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: var(--text-primary);
  border-bottom: 1px solid var(--border-highlight);
  padding-bottom: 4px;
}
.trend-tag {
  display: inline-block;
  background-color: var(--bg-tertiary);
  color: var(--text-muted);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 11px;
  margin: 2px;
}
.leaderboard-list {
  margin: 0;
  padding-left: 20px;
  font-size: 12px;
  color: var(--text-muted);
}
.anomaly-item {
  font-size: 12px;
  margin-bottom: 4px;
  color: var(--text-muted);
}
.anomaly-item .high {
  color: #ff4444;
}
.empty-state {
  font-size: 12px;
  color: var(--text-secondary);
  font-style: italic;
}
.corax-btn {
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
  border: 1px solid #555;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 12px;
}
.corax-btn:hover {
  background: #444;
}
.replay-btn {
  width: 100%;
  margin-bottom: 10px;
}
.replay-viewport {
  background-color: var(--bg-secondary);
  border: 1px solid var(--border-highlight);
  padding: 8px;
  border-radius: 4px;
  font-size: 11px;
  color: var(--text-muted);
  min-height: 80px;
}
.replay-platform {
  color: var(--text-muted);
  text-transform: uppercase;
}
</style>
