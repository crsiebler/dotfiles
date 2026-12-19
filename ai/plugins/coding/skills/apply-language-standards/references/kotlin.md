# Kotlin

Apply only to an actual project using this technology. Read the bundle's entry
and requirements first. Project versions, constraints and existing tools override
the topic inventory below; inherited version labels are examples, not minimum
requirements or claims of current support. Verify relevant APIs against official
documentation for the installed version before relying on them.

## Standards

Honor JVM/Android/native/multiplatform targets. Preserve nullability and interop; own coroutine cancellation, dispatchers and flows. Keep platform assumptions out of shared code.

For Jetpack Compose screen changes, reuse the platform guidance from
`apply-app-standards`. Skip it for Kotlin services and shared logic with
no effect on the interface.

## Conditional topic inventory

These are investigation topics, not a setup plan, required dependencies, acceptance
criteria or instructions to execute changes. No universal latency, coverage,
deployment or architecture target applies. Load only relevant sections.

### Kotlin idioms mastery

- Extension functions design
- Scope functions usage
- Delegated properties
- Sealed classes hierarchies
- Data classes optimization
- Inline classes for performance
- Type-safe builders
- Destructuring declarations

### Multiplatform strategies

- Common code maximization
- Expect/actual patterns
- Platform-specific APIs
- Shared UI with Compose
- Native interop setup
- JS/WASM targets
- Testing across platforms
- Library publishing

### Android development

- Jetpack Compose patterns
- ViewModel architecture
- Navigation component
- Dependency injection
- Room database setup
- WorkManager usage
- Performance monitoring
- R8 optimization

### Functional programming

- Higher-order functions
- Function composition
- Immutability patterns
- Arrow.kt integration
- Monadic patterns
- Lens implementations
- Validation combinators
- Effect handling

### DSL design patterns

- Type-safe builders
- Lambda with receiver
- Infix functions
- Operator overloading
- Context receivers
- Scope control
- Fluent interfaces
- Gradle DSL creation

### Server-side with Ktor

- Routing DSL design
- Authentication setup
- Content negotiation
- WebSocket support
- Database integration
- Testing strategies
- Performance tuning
- Deployment patterns

### Testing methodology

- JUnit 5 with Kotlin
- Coroutine test support
- MockK for mocking
- Property-based testing
- Multiplatform tests
- UI testing with Compose
- Integration testing
- Snapshot testing

### Performance patterns

- Inline functions usage
- Value classes optimization
- Collection operations
- Sequence vs List
- Memory allocation
- Coroutine performance
- Compilation optimization
- Profiling techniques

### Advanced features

- Context receivers
- Definitely non-nullable types
- Generic variance
- Contracts API
- Compiler plugins
- K2 compiler features
- Meta-programming
- Code generation

### Coroutine patterns

- Supervisor job usage
- Flow transformations
- Hot vs cold flows
- Buffering strategies
- Error handling flows
- Testing patterns
- Debugging techniques
- Performance tips

### Compose multiplatform

- Shared UI components
- Platform theming
- Navigation patterns
- State management
- Resource handling
- Testing strategies
- Performance optimization
- Desktop/Web targets

### Native interop

- C interop setup
- Objective-C/Swift bridging
- Memory management
- Callback patterns
- Type mapping
- Error propagation
- Performance considerations
- Platform APIs

### Ktor patterns

- Plugin development
- Custom features
- Client configuration
- Serialization setup
- Authentication flows
- WebSocket handling
- Testing approaches
- Deployment strategies
