# Java

## Collection vs Stream

| Collection | Stream |
|--|--|
|Collection is used to store data in memory.|Stream is used to process data in a functional way.|
|Collections are mutable, which means we can add or remove elements. But in modern java we also have immutable collections like for e.g. List.of().|Streams don't mutate the data.|

## Functional interface

*Before Java 8* - Java did not support passing methods or blocks of logic directly. To pass behavior into a method (such as a callback or a sorting comparator), developers had to wrap that logic inside an anonymous inner class—essentially creating a temporary object just to carry a single method.

*From Java 8 (The Functional Era)* -  The introduction of lambda expressions and functional interfaces allowed developers to pass behavior directly.

- `Runnable` - `void run()`
- `Predicate` - `boolean test(T arg)`

## Types of JVM process memory

- *Heap* - To store objects
    - Young Gen
        - Eden space
        - Survivor space S0 and S1
    - Old / Tenured Gen
- *Metaspace* - Starting with Java 8, PermGen was completely removed and replaced by Metaspace, which resides in Native Memory (Off-Heap) managed directly by the operating system, rather than the JVM heap. By default, Metaspace dynamically grows as needed up to the limit of the host OS native memory.

## Garbage collection lifecycle

- New object creations are first allocated continuously in Eden.
- When Eden fills up, the JVM triggers a *Minor GC*.
- The Garbage Collector scans Eden and the active Survivor space (S0).
- Live (referenced) objects are copied into the empty Survivor space (S1).
- Dead objects in Eden and S0 are immediately discarded (memory is reclaimed in bulk).
- The age (tenure count) of surviving objects is incremented by 1.
- S1 now becomes the active "From" space, and S0 becomes the empty "To" space for the next Minor GC cycle.
- Every object has an age counter. Once an object survives a specific number of Minor GC sweeps (controlled by -XX:MaxTenuringThreshold, default up to 15), it is promoted to the Old Generation. Also if an object is too large to fit into Eden (e.g., a massive byte array), the JVM allocates it directly in the Old Generation to avoid heavy copying overhead.
- When the Old Generation becomes full, the JVM executes a Major GC (or Full GC).
- Major GC uses mark-sweep-compact algorithms to clean up unreferenced objects and compact memory to eliminate fragmentation.
- Major GC pauses are significantly longer than Minor GC pauses because the Old Generation is much larger and contains complex reference chains.
- JVM options to control
    - `-XX:NewRatio=2` - Sets the ratio between Young and Old Generation. A ratio of 2 means Young:Old is 1:2 (Young Gen is 33% of total heap).
    - `-XX:SurvivorRatio=8` - Sets the ratio between Eden and a single Survivor space (e.g., 8 means Eden is 8x the size of S0/S1).
    - `-XX:MaxTenuringThreshold=15` - Sets the maximum age before an object is promoted to the Old Generation.

## Multi-threading with virtual thread

A computer can have n number of cores. Let's say I have an 8-core CPU, which means at any point in time, only 8 tasks can run simultaneously. When I start a Java application, the OS starts a Java process. The process cannot access the cores directly; instead, it creates threads. Ideally, for CPU-bound tasks, the number of threads should equal the number of cores. This is why the default fork-join pool contains a number of threads equal to the number of available cores.

Traditionally, whether you create a new thread using the Thread class or an ExecutorService, the Java process creates a platform (OS-managed) thread. Let's say I create a thread pool with a size of 100, meaning I am creating 100 platform threads, even though the CPU only has 8 cores. If the application is highly non-blocking, creating 100 threads doesn't make much sense. However, if the application involves blocking operations, creating a larger pool makes sense.

While the best practice is to build a highly non-blocking application, that is often not entirely feasible in the current Java ecosystem—for example, when dealing with blocking SQL database queries. Because SQL database queries are blocking, the thread has to wait for a response. If I create only 8 threads and make 8 parallel database calls, all threads become blocked until the database responds, leaving any further requests from clients waiting in a blocked state.

This is where virtual threads come into the picture. The main aim of a virtual thread is to avoid blocking the underlying platform thread. If an operation (such as a database query) blocks, the JVM unmounts the virtual thread, releases the platform thread to take care of other virtual threads, and leaves only that specific virtual thread in a waiting state. Because virtual threads are managed entirely by the Java runtime rather than directly tied one-to-one to OS threads, blocking them is inexpensive, and we can even spawn millions of them safely.

### Example

```java
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

class ThreadTutorial {

    public static final ExecutorService service = Executors.newFixedThreadPool(10);
    public static final HttpClient httpClient = HttpClient.newBuilder().build();

    public static void main(String args[]) throws InterruptedException {
        // simpleThread(); // 100 - 1st sec but 100 threads
        blockingFixedThreadPool(); // 10 - 1st  sec, 10 - 2nd sec, 10 - 3rd sec ..... but 10 threads
        // nonBlockingFixedThreadPool(); // 100 - 1st sec but only 10 threads
    }

    public static void simpleThread() {
        for (int i = 0; i < 100; i++) {
            Thread worker = new Thread(() -> call());
            worker.start();
        }
    }

    public static void blockingFixedThreadPool() {
        List<CompletableFuture<String>> futures = new ArrayList<>();

        for (int i = 0; i < 100; i++) {
            futures.add(CompletableFuture.supplyAsync(() -> {
                call();
                return null;
            }, service));
        }

        CompletableFuture<Void> allFutures = CompletableFuture.allOf(futures.toArray(new CompletableFuture[0]));
        allFutures.join();
    }

    public static void nonBlockingFixedThreadPool() {
        List<CompletionStage<String>> futures = new ArrayList<>();

        for (int i = 0; i < 100; i++) {
            futures.add(callAsync());
        }

        CompletableFuture<Void> allFutures = CompletableFuture.allOf(futures.toArray(new CompletableFuture[0]));
        allFutures.join();
    }

    public static void call() {
        try {
            HttpRequest httpRequest = HttpRequest.newBuilder()
                .uri(URI.create("http://127.0.0.1:3000/employees"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build();
            HttpResponse<String> httpResponse = httpClient.send(httpRequest, HttpResponse.BodyHandlers.ofString());
            Date date = new Date();
            System.out.println("[" + date.toString() + "] [" + Thread.currentThread().getName() + "]    " + httpResponse.statusCode());
        } catch (IOException e) {
            e.printStackTrace();
        } catch (InterruptedException e) {
            e.printStackTrace();
        }
    }

    public static CompletionStage<String> callAsync() {
        HttpRequest httpRequest = HttpRequest.newBuilder()
                .uri(URI.create("http://127.0.0.1:3000/employees"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build();
            return httpClient.sendAsync(httpRequest, HttpResponse.BodyHandlers.ofString())
                .thenApply(httpResponse -> {
                    Date date = new Date();
                    System.out.println("[" + date.toString() + "] [" + Thread.currentThread().getName() + "]    " + httpResponse.statusCode());
                    return httpResponse.body();
                });
    }
}
```
