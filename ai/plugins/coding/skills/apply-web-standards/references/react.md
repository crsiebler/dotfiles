# React

Apply only to an actual project using this technology. Read the bundle's entry
and requirements first. Project versions, constraints and existing tools override
the topic inventory below; inherited version labels are examples, not minimum
requirements or claims of current support. Verify relevant APIs against official
documentation for the installed version before relying on them.

## Standards

Follow the project's React and renderer versions and existing state patterns.
Trace a user interaction through state changes, rendering, persistence and
recovery. Test the interaction when authorized. In review, tie defects to
observable consequences. Separate optional restructuring from fixes.
Measure before memoizing.

### Organize by feature

- Default to user capabilities such as contact, article editing or team
  generation. Colocate each feature's components, hooks, validation, state and
  unit tests. A small feature can be a handful of adjacent files. Add folders
  only when they clarify ownership.
- Keep composition in screens and routes. Extract cohesive responsibilities
  such as submission, reconciliation or presentation when they change
  independently. File length alone is insufficient reason to split.
- Keep simple rules in the feature. Extract a framework-independent domain
  module when rules are complex or shared across workflows. For example,
  team eligibility can serve both search and generation. Test it without React,
  browser storage or network access. Keep I/O in adapters.
- Let features consume domain rules, infrastructure and shared UI. Share a
  deliberate public interface across features. Avoid circular imports, deep
  imports into another feature's internals and catch-all utility files.
- Keep product controls near their consumers. Promote proven reuse within the
  app first. Generic accessible controls can live in a shared design system
  organized by purpose (forms, feedback, navigation). Keep branding, business
  validation, submission and store choices with the app. Prefer composition
  and explicit controlled or uncontrolled contracts over many boolean props.
- Atomic Design remains useful for composition. Respect required layer names,
  aliases and existing layouts. For an authorized migration, move one feature
  at a time and preserve consumers, focus, keyboard behavior and tests.

### Choose one owner per value

Identify who reads and writes the value, how long it must survive and what
resets it. Use the smallest scope that covers those consumers.

| Need | Default |
| --- | --- |
| Totals, filters applied to data, eligibility | Derive during render or in pure selectors. Avoid effect-synchronized copies. |
| Drawer, field, active tab | Local `useState`. Lift to the nearest common owner and pass props or children when shared. |
| Coupled transitions | Feature-local `useReducer`. Represent pending, success and failure as distinct states. Keep results with the inputs that produced them. |
| Shared subtree dependency | Scope Context to the workflow. Separate unrelated values with different lifetimes or update rates. |
| Shareable navigation, search, pagination | Use the URL. Distinguish pending text from the committed query. |
| Server records | Keep the server authoritative. Reuse the project's data layer or query cache. Specify refresh and invalidation before adding a client copy. |
| Preferences and durable drafts | Use a storage adapter. Validate restored values, handle version changes and storage failure, and exclude secrets. |
| Timers, DOM handles, request identities | Use refs for imperative values. Keep rendered state reactive. |

Use effects for external synchronization. Check dependencies, stale closures,
cleanup and cancellation. Ignore obsolete responses after a query or identity
change. For external subscriptions, use the project's supported snapshot
integration. Verify initial rendering and hydration agree.

For [interactive controls](interface.md), keep the owning component and
its key stable across pending, success and retry. Animate the inner glyph
or feedback layer. Remounting the button can discard focus or local state.
Check that rapid activation, unmount and late responses leave a single
current result and no stale reset timer.

### Runtime validation and Zod

- Keep TypeScript checks for compile-time correctness. Prefer Zod for new
  runtime schemas at trust boundaries when compatible with the project.
  Reuse sound validators and shared contracts. Neither Zod nor a form library
  is a required dependency.
- Treat form submissions, URL parameters, API responses, imported JSON and
  restored drafts as untrusted. Parse at entry and consume the parsed result.
  A type assertion cannot validate a payload. Avoid rechecking trusted internal
  props at every component.
- Keep schemas near the feature or shared domain contract. Infer types from
  schemas. When transforming values, distinguish raw `z.input<typeof schema>`
  from parsed `z.output<typeof schema>`. Define how blanks, missing values and
  repeated fields map to domain values before coercion.
- For expected validation failures, use `safeParse` or its async equivalent
  as appropriate. Associate issues with the correct field or form, preserve
  safe edits and avoid exposing sensitive values. Test malformed, boundary
  and transformed inputs alongside the project's typecheck.

### Choose form tooling independently

- Keep ordinary forms local using native controls, form actions or a focused
  hook. Zod can validate a simple contact form directly.
- Prefer React Hook Form when editable field arrays, conditional sections or
  per-field dirty and touched tracking would otherwise require substantial
  bookkeeping. For example, an editor with repeatable affiliate links can
  use `useFieldArray` with stable field IDs as keys. Verify that edits and
  errors follow the right row after removal or reordering.
- Keep one owner for live field values. Register native inputs directly and
  adapt controlled widgets at the feature boundary. Keep design-system inputs
  usable without a form library. When integrating Zod, verify resolver and
  schema version compatibility and submit the validated output.
- For cross-route drafts, define when to restore, checkpoint and reset values.
  Avoid mirroring each keystroke into Zustand. Keep validation, submission and
  feedback distinct. Preserve input on failure. Report successful generation
  separately from failed storage or clipboard writes.

### Zustand and shared client state

Consider Zustand when independent consumers need selective subscriptions
or a draft must survive navigation. Keep sound existing solutions. A local
drawer or contact form alone rarely warrants a store.

- Colocate stores with their feature. Keep notifications, galleries and form
  drafts separate. Select only the values or actions a consumer uses.
- Expose operations that preserve invariants. For example, `openGallery`
  validates the collection and index together before showing the gallery.
- For scoped drafts, Context can distribute a stable store instance created
  per provider. Subscribe through selectors. Define reset and persistence
  boundaries for account, workspace and session changes.
- Check edits across navigation, identity switches, interrupted requests and
  failed saves. Verify that unrelated updates preserve the current draft and
  that a new identity cannot see the previous draft.

## Conditional topic inventory

These are investigation topics, not a setup plan, required dependencies, acceptance
criteria or instructions to execute changes. No universal latency, coverage,
deployment or architecture target applies. Load only relevant sections.

### Advanced React patterns

- Compound components
- Render props pattern
- Higher-order components
- Custom hooks design
- Context optimization
- Ref forwarding
- Portals usage
- Lazy loading

### State management

- Redux Toolkit
- Zustand selectors and store lifetime
- Jotai atoms
- Recoil patterns
- Context API
- Local state
- Server state
- URL state

### Performance optimization

- React.memo usage
- useMemo patterns
- useCallback optimization
- Code splitting
- Bundle analysis
- Virtual scrolling
- Concurrent features
- Selective hydration

### Server-side rendering

- Next.js integration
- Remix patterns
- Server components
- Streaming SSR
- Progressive enhancement
- SEO optimization
- Data fetching
- Hydration strategies

### Testing strategies

- React Testing Library
- Jest configuration
- Cypress E2E
- Component testing
- Hook testing
- Integration tests
- Performance testing
- Accessibility testing

### React ecosystem

- React Query/TanStack
- React Hook Form
- Framer Motion
- React Spring
- Material-UI
- Ant Design
- Tailwind CSS
- Styled Components

### Component patterns

- Atomic design
- Container/presentational
- Controlled components
- Error boundaries
- Suspense boundaries
- Portal patterns
- Fragment usage
- Children patterns

### Hooks mastery

- useState patterns
- useEffect optimization
- useContext best practices
- useReducer complex state
- useMemo calculations
- useCallback functions
- useRef DOM/values
- Custom hooks library

### Concurrent features

- useTransition
- useDeferredValue
- Suspense for data
- Error boundaries
- Streaming HTML
- Progressive hydration
- Selective hydration
- Priority scheduling

### Migration strategies

- Class to function components
- Legacy lifecycle methods
- State management migration
- Testing framework updates
- Build tool migration
- TypeScript adoption
- Performance upgrades
- Gradual modernization

### React patterns

- Component composition
- State management
- Effect management
- Performance optimization
- Error handling
- Code splitting
- Progressive enhancement
- Testing coverage

### Modern features

- Server components
- Streaming SSR
- React transitions
- Concurrent rendering
- Automatic batching
- Suspense for data
- Error boundaries
- Hydration optimization
